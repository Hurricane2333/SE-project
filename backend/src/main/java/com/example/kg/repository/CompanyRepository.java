package com.example.kg.repository;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.Company;
import org.springframework.data.neo4j.repository.Neo4jRepository;
import org.springframework.data.neo4j.repository.query.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

/**
 * 公司数据访问层
 */
@Repository
public interface CompanyRepository extends Neo4jRepository<Company, String> {

    /**
     * 分页查询公司
     */
    @Query("MATCH (c:Company) RETURN c SKIP $skip LIMIT $limit")
    List<Company> findAllWithPagination(@Param("skip") int skip, @Param("limit") int limit);

    /**
     * 统计公司总数
     */
    @Query("MATCH (c:Company) RETURN count(c)")
    long countAll();

    /**
     * 查询公司及其岗位数量
     */
    @Query("MATCH (c:Company)<-[:OFFERED_BY]-(p:Position) RETURN c.id as name, count(p) as count ORDER BY count DESC")
    List<StatsDTO> getCompanyPositionCount();
}