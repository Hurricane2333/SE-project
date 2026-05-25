package com.example.kg.controller;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.City;
import com.example.kg.service.CityService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 城市控制器
 */
@RestController
@RequestMapping("/api/cities")
@RequiredArgsConstructor
@Slf4j
public class CityController {

    private final CityService cityService;

    /**
     * 获取所有城市
     */
    @GetMapping
    public ResponseEntity<List<City>> getAllCities() {
        return ResponseEntity.ok(cityService.getAllCities());
    }

    /**
     * 分页获取城市
     */
    @GetMapping("/page")
    public ResponseEntity<java.util.Map<String, Object>> getCitiesPage(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size) {
        return ResponseEntity.ok(cityService.getCitiesPage(page, size));
    }

    /**
     * 根据ID获取城市
     */
    @GetMapping("/{id}")
    public ResponseEntity<City> getCityById(@PathVariable String id) {
        return cityService.getCityById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * 获取城市岗位数量统计
     */
    @GetMapping("/stats")
    public ResponseEntity<List<StatsDTO>> getCityPositionCount() {
        return ResponseEntity.ok(cityService.getCityPositionCount());
    }

    /**
     * 创建城市
     */
    @PostMapping
    public ResponseEntity<City> createCity(@RequestBody City city) {
        return ResponseEntity.ok(cityService.createCity(city));
    }

    /**
     * 删除城市
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteCity(@PathVariable String id) {
        cityService.deleteCity(id);
        return ResponseEntity.noContent().build();
    }
}