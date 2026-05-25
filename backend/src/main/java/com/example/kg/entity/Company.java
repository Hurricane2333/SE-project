package com.example.kg.entity;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.springframework.data.neo4j.core.schema.Id;
import org.springframework.data.neo4j.core.schema.Node;

/**
 * 公司实体
 */
@Node("Company")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Company {

    @Id
    private String id;

    /**
     * 返回名称（映射到数据库的id字段）
     */
    @JsonProperty("name")
    public String getName() {
        return this.id;
    }
}