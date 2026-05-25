package com.example.kg.controller;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.Skill;
import com.example.kg.service.SkillService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 技能控制器
 */
@RestController
@RequestMapping("/api/skills")
@RequiredArgsConstructor
@Slf4j
public class SkillController {

    private final SkillService skillService;

    /**
     * 获取所有技能
     */
    @GetMapping
    public ResponseEntity<List<Skill>> getAllSkills() {
        return ResponseEntity.ok(skillService.getAllSkills());
    }

    /**
     * 分页获取技能
     */
    @GetMapping("/page")
    public ResponseEntity<java.util.Map<String, Object>> getSkillsPage(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size) {
        return ResponseEntity.ok(skillService.getSkillsPage(page, size));
    }

    /**
     * 根据ID获取技能
     */
    @GetMapping("/{id}")
    public ResponseEntity<Skill> getSkillById(@PathVariable String id) {
        return skillService.getSkillById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * 获取技能使用频率统计
     */
    @GetMapping("/frequency")
    public ResponseEntity<List<StatsDTO>> getSkillFrequency(@RequestParam(defaultValue = "10") int limit) {
        return ResponseEntity.ok(skillService.getSkillFrequency(limit));
    }

    /**
     * 创建技能
     */
    @PostMapping
    public ResponseEntity<Skill> createSkill(@RequestBody Skill skill) {
        return ResponseEntity.ok(skillService.createSkill(skill));
    }

    /**
     * 删除技能
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteSkill(@PathVariable String id) {
        skillService.deleteSkill(id);
        return ResponseEntity.noContent().build();
    }

    /**
     * 获取技能统计
     */
    @GetMapping("/stats")
    public ResponseEntity<java.util.Map<String, Object>> getStats() {
        return ResponseEntity.ok(java.util.Map.of("count", skillService.count()));
    }
}