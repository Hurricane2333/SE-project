package com.example.kg.repository;

import com.example.kg.dto.PositionRecommendationDTO;
import com.example.kg.entity.Position;
import org.neo4j.driver.Record;
import org.neo4j.driver.types.Node;
import org.springframework.data.neo4j.core.Neo4jClient;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;

@Repository
public class PositionRepositoryCustom {

    private final Neo4jClient neo4jClient;

    public PositionRepositoryCustom(Neo4jClient neo4jClient) {
        this.neo4jClient = neo4jClient;
    }

    public List<PositionRecommendationDTO> recommendPositionsWithScore(
            List<String> skills,
            String city,
            Double minSalary,
            int skip,
            int limit) {

        String cypher = "MATCH (p:Position)-[:REQUIRES]->(s:Skill) " +
                "WITH p, collect(toLower(s.id)) AS positionSkills " +
                "WHERE ($city IS NULL OR toLower(p.city) = toLower($city)) " +
                "AND ($minSalary IS NULL OR p.salary_min >= $minSalary) " +
                "WITH p, positionSkills, " +
                "[s IN $skills WHERE toLower(s) IN positionSkills] AS matchedSkills " +
                "WHERE size(matchedSkills) > 0 " +
                "WITH p, toFloat(size(matchedSkills)) / size(positionSkills) AS matchScore, matchedSkills, positionSkills " +
                "ORDER BY matchScore DESC, p.salary_max DESC " +
                "SKIP $skip LIMIT $limit " +
                "RETURN p, matchScore, matchedSkills, positionSkills";

        List<PositionRecommendationDTO> result = new ArrayList<>();
        neo4jClient.query(cypher)
                .bind(skills).to("skills")
                .bind(city).to("city")
                .bind(minSalary).to("minSalary")
                .bind(skip).to("skip")
                .bind(limit).to("limit")
                .fetchAs(PositionRecommendationDTO.class)
                .mappedBy((typeSystem, record) -> {
                    PositionRecommendationDTO dto = mapToDTO(record);
                    result.add(dto);
                    return dto;
                })
                .all();

        return result;
    }

    private PositionRecommendationDTO mapToDTO(Record record) {
        Node positionNode = record.get("p").asNode();
        Double matchScore = record.get("matchScore").asDouble();

        List<String> matchedSkills = record.get("matchedSkills").asList(
            value -> value != null ? value.asString() : null
        );

        // 从 positionSkills (小写) 计算 missingSkills
        List<String> positionSkills = record.get("positionSkills").asList(
            value -> value != null ? value.asString() : null
        );

        // 将 matchedSkills 转为小写集合，用于计算缺失技能
        List<String> matchedSkillsLower = matchedSkills.stream()
            .map(String::toLowerCase)
            .toList();

        // missingSkills = positionSkills - matchedSkillsLower
        List<String> missingSkills = positionSkills.stream()
            .filter(skill -> !matchedSkillsLower.contains(skill))
            .toList();

        Position position = new Position();
        position.setId(positionNode.get("id").asString(null));
        position.setName(positionNode.get("name").asString(null));
        position.setNameCn(positionNode.get("name_cn").asString(null));
        position.setSalaryText(positionNode.get("salary_text").asString(null));
        position.setSalaryMin(positionNode.containsKey("salary_min") && !positionNode.get("salary_min").isNull() ? positionNode.get("salary_min").asDouble() : null);
        position.setSalaryMax(positionNode.containsKey("salary_max") && !positionNode.get("salary_max").isNull() ? positionNode.get("salary_max").asDouble() : null);
        position.setCity(positionNode.get("city").asString(null));
        position.setCityDisplay(positionNode.get("city_display").asString(null));
        position.setWorkingExp(positionNode.get("working_exp").asString(null));
        position.setEduLevel(positionNode.get("edu_level").asString(null));
        position.setLevel(positionNode.get("level").asString(null));
        position.setCompanyName(positionNode.get("company_name").asString(null));
        position.setCompanyType(positionNode.get("company_type").asString(null));
        position.setCompanyScale(positionNode.get("company_scale").asString(null));
        position.setBasePosition(positionNode.get("base_position").asString(null));
        position.setPromotionPath(positionNode.get("promotion_path").asString(null));
        position.setDetailUrl(positionNode.get("detail_url").asString(null));

        return new PositionRecommendationDTO(position, matchScore, matchedSkills, missingSkills);
    }
}
