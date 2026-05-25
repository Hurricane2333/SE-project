package com.example.kg.dto;

import com.example.kg.entity.Position;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;

/**
 * 职位推荐结果DTO，包含职位、技能匹配度和详细技能信息
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class PositionRecommendationDTO {
    private Position position;
    private Double matchScore;
    private List<String> matchedSkills;   // 已匹配技能
    private List<String> missingSkills;   // 缺失技能（还需学习）
}
