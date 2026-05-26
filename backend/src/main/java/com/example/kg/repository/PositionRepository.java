package com.example.kg.repository;

import com.example.kg.entity.Position;
import org.springframework.data.neo4j.repository.Neo4jRepository;
import org.springframework.data.neo4j.repository.query.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * 岗位数据访问层
 */
@Repository
public interface PositionRepository extends Neo4jRepository<Position, String> {

    /**
     * 根据名称查询岗位
     */
    List<Position> findByNameContaining(String name);

    /**
     * 根据层级查询岗位
     */
    List<Position> findByLevel(String level);

    /**
     * 根据城市查询岗位
     */
    @Query("MATCH (p:Position)-[:LOCATED_IN]->(c:City) WHERE c.id = $cityName RETURN p")
    List<Position> findByCityName(@Param("cityName") String cityName);

    /**
     * 查询岗位及其所需技能
     */
    @Query("MATCH (p:Position)-[:REQUIRES]->(s:Skill) WHERE p.name CONTAINS $name RETURN p, collect(s) as skills")
    List<Position> findPositionsWithSkills(@Param("name") String name);

    /**
     * 查询所有岗位（带技能信息）
     */
    @Query("MATCH (p:Position)-[:REQUIRES]->(s:Skill) RETURN p, collect(s) as skills")
    List<Position> findAllWithSkills();

    /**
     * 根据技能查询岗位
     */
    @Query("MATCH (p:Position)-[:REQUIRES]->(s:Skill) WHERE s.id = $skillName RETURN p")
    List<Position> findBySkillName(@Param("skillName") String skillName);

    /**
     * 查询岗位晋升路径
     */
    @Query("MATCH (p:Position)-[:PROMOTES_TO]->(target) WHERE p.name = $positionName RETURN target")
    List<Position> findPromotionTargets(@Param("positionName") String positionName);

    /**
     * 分页查询所有岗位
     */
    @Query("MATCH (p:Position) RETURN p SKIP $skip LIMIT $limit")
    List<Position> findAllWithPagination(@Param("skip") int skip, @Param("limit") int limit);

    /**
     * 统计岗位总数
     */
    @Query("MATCH (p:Position) RETURN count(p)")
    long countAll();

    /**
     * 统计推荐岗位总数
     */
    @Query("MATCH (p:Position)-[:REQUIRES]->(s:Skill) " +
           "WITH p, collect(toLower(s.id)) AS positionSkills " +
           "WHERE ($city IS NULL OR toLower(p.city) = toLower($city)) " +
           "AND ($minSalary IS NULL OR p.salary_max >= $minSalary) " +
           "WITH p, [s IN $skills WHERE toLower(s) IN positionSkills] AS intersection " +
           "WHERE size(intersection) > 0 " +
           "RETURN count(p)")
    long countRecommendPositions(
            @Param("skills") List<String> skills,
            @Param("city") String city,
            @Param("minSalary") Double minSalary);

    /**
     * 查询岗位晋升路径（排除自身，按平均薪资排序）
     */
    @Query("MATCH path = (start:Position)-[:PROMOTES_TO*1..5]->(end:Position) " +
           "WHERE start.id = $positionId " +
           "WITH path, (end.salary_min + end.salary_max) * end.salary_months / 24.0 as avgSalary " +
           "ORDER BY avgSalary DESC " +
           "LIMIT 20 " +
           "RETURN tail(nodes(path))")
    List<List<Position>> getCareerPath(@Param("positionId") String positionId);
}
