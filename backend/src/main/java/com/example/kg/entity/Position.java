package com.example.kg.entity;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.springframework.data.neo4j.core.schema.Id;
import org.springframework.data.neo4j.core.schema.Node;
import org.springframework.data.neo4j.core.schema.Property;

import java.util.List;

/**
 * 岗位实体
 */
@Node("Position")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Position {

    @Id
    private String id;

    private String name;
    @Property("name_cn")
    private String nameCn;
    @Property("salary_text")
    private String salaryText;
    @Property("salary_min")
    private Double salaryMin;
    @Property("salary_max")
    private Double salaryMax;
    @Property("salary_months")
    private Integer salaryMonths;
    private String city;
    @Property("city_display")
    private String cityDisplay;
    @Property("working_exp")
    private String workingExp;
    @Property("edu_level")
    private String eduLevel;
    @Property("company_type")
    private String companyType;
    @Property("company_scale")
    private String companyScale;
    @Property("company_industry")
    private String companyIndustry;
    @Property("company_name")
    private String companyName;
    @Property("detail_url")
    private String detailUrl;
    private String source;
    private String level;
    @Property("base_position")
    private String basePosition;
    @Property("promotion_path")
    private String promotionPath;
    @Property("promotion_levels")
    private List<String> promotionLevels;
}