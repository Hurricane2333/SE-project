package com.example.kg.controller;

import com.example.kg.entity.Position;
import com.example.kg.service.PositionService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * 岗位控制器
 */
@RestController
@RequestMapping("/api/positions")
@RequiredArgsConstructor
@Slf4j
public class PositionController {

    private final PositionService positionService;

    /**
     * 获取所有岗位
     */
    @GetMapping
    public ResponseEntity<List<Position>> getAllPositions() {
        return ResponseEntity.ok(positionService.getAllPositions());
    }

    /**
     * 分页获取岗位
     */
    @GetMapping("/page")
    public ResponseEntity<Map<String, Object>> getPositionsByPage(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size) {
        List<Position> positions = positionService.getPositionsByPage(page, size);
        long total = positionService.getTotalCount();
        return ResponseEntity.ok(Map.of(
                "data", positions,
                "total", total,
                "page", page,
                "pageSize", size
        ));
    }

    /**
     * 根据ID获取岗位
     */
    @GetMapping("/{id}")
    public ResponseEntity<Position> getPositionById(@PathVariable String id) {
        return positionService.getPositionById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * 根据名称搜索岗位
     */
    @GetMapping("/search")
    public ResponseEntity<List<Position>> searchByName(@RequestParam String name) {
        return ResponseEntity.ok(positionService.searchByName(name));
    }

    /**
     * 根据层级获取岗位
     */
    @GetMapping("/level/{level}")
    public ResponseEntity<List<Position>> getByLevel(@PathVariable String level) {
        return ResponseEntity.ok(positionService.getByLevel(level));
    }

    /**
     * 根据城市获取岗位
     */
    @GetMapping("/city/{cityName}")
    public ResponseEntity<List<Position>> getByCity(@PathVariable String cityName) {
        return ResponseEntity.ok(positionService.getByCity(cityName));
    }

    /**
     * 根据技能获取岗位
     */
    @GetMapping("/skill/{skillName}")
    public ResponseEntity<List<Position>> getBySkill(@PathVariable String skillName) {
        return ResponseEntity.ok(positionService.getBySkill(skillName));
    }

    /**
     * 获取岗位晋升路径
     */
    @GetMapping("/promotion")
    public ResponseEntity<List<Position>> getPromotionTargets(@RequestParam String positionName) {
        return ResponseEntity.ok(positionService.getPromotionTargets(positionName));
    }

    /**
     * 创建岗位
     */
    @PostMapping
    public ResponseEntity<Position> createPosition(@RequestBody Position position) {
        return ResponseEntity.ok(positionService.createPosition(position));
    }

    /**
     * 更新岗位
     */
    @PutMapping("/{id}")
    public ResponseEntity<Position> updatePosition(@PathVariable String id, @RequestBody Position position) {
        return ResponseEntity.ok(positionService.updatePosition(id, position));
    }

    /**
     * 删除岗位
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deletePosition(@PathVariable String id) {
        positionService.deletePosition(id);
        return ResponseEntity.noContent().build();
    }

    /**
     * 获取岗位统计
     */
    @GetMapping("/stats")
    public ResponseEntity<Map<String, Object>> getStats() {
        return ResponseEntity.ok(Map.of("count", positionService.count()));
    }

    /**
     * 职位推荐
     */
    @GetMapping("/recommend")
    public ResponseEntity<Map<String, Object>> recommendPositions(
            @RequestParam List<String> skills,
            @RequestParam(required = false) String city,
            @RequestParam(required = false) Double minSalary,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size) {
        return ResponseEntity.ok(positionService.recommendPositions(
                skills, city, minSalary, page, size));
    }

    /**
     * 获取职业路径
     */
    @GetMapping("/career-path")
    public ResponseEntity<List<List<Position>>> getCareerPath(@RequestParam String positionId) {
        return ResponseEntity.ok(positionService.getCareerPath(positionId));
    }
}