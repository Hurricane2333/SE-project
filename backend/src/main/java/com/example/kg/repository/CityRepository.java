package com.example.kg.repository;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.City;
import org.springframework.data.neo4j.repository.Neo4jRepository;
import org.springframework.data.neo4j.repository.query.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * 城市数据访问层
 */
@Repository
public interface CityRepository extends Neo4jRepository<City, String> {

    /**
     * 分页查询城市
     */
    @Query("MATCH (c:City) RETURN c SKIP $skip LIMIT $limit")
    List<City> findAllWithPagination(@Param("skip") int skip, @Param("limit") int limit);

    /**
     * 统计城市总数
     */
    @Query("MATCH (c:City) RETURN count(c)")
    long countAll();

    /**
     * 获取城市岗位数量统计
     */
    @Query("MATCH (c:City)<-[:LOCATED_IN]-(p:Position) RETURN c.id as name, count(p) as count ORDER BY count DESC")
    List<StatsDTO> getCityPositionCount();
}