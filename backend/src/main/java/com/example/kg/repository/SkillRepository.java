package com.example.kg.repository;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.Skill;
import org.springframework.data.neo4j.repository.Neo4jRepository;
import org.springframework.data.neo4j.repository.query.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * 技能数据访问层
 */
@Repository
public interface SkillRepository extends Neo4jRepository<Skill, String> {

    /**
     * 分页查询技能
     */
    @Query("MATCH (s:Skill) RETURN s SKIP $skip LIMIT $limit")
    List<Skill> findAllWithPagination(@Param("skip") int skip, @Param("limit") int limit);

    /**
     * 统计技能总数
     */
    @Query("MATCH (s:Skill) RETURN count(s)")
    long countAll();

    /**
     * 查询技能及其相关岗位
     */
    @Query("MATCH (s:Skill)<-[:REQUIRES]-(p:Position) WHERE s.id = $skillId RETURN s, collect(p) as positions")
    List<Skill> findSkillWithPositions(String skillId);

    /**
     * 获取技能使用频率统计
     */
    @Query("MATCH (s:Skill)<-[:REQUIRES]-(p:Position) RETURN s.id as name, count(p) as count ORDER BY count DESC")
    List<StatsDTO> getSkillFrequency();
}