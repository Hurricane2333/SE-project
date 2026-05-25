package com.example.kg.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * 统计结果DTO
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class StatsDTO {
    private String name;
    private Long count;
}