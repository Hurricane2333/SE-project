package com.example.kg.entity;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.springframework.data.neo4j.core.schema.Id;
import org.springframework.data.neo4j.core.schema.Node;

/**
 * 技能实体
 */
@Node("Skill")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Skill {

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