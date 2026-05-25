package com.example.kg.controller;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.Company;
import com.example.kg.service.CompanyService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 公司控制器
 */
@RestController
@RequestMapping("/api/companies")
@RequiredArgsConstructor
@Slf4j
public class CompanyController {

    private final CompanyService companyService;

    /**
     * 获取所有公司
     */
    @GetMapping
    public ResponseEntity<List<Company>> getAllCompanies() {
        return ResponseEntity.ok(companyService.getAllCompanies());
    }

    /**
     * 分页获取公司
     */
    @GetMapping("/page")
    public ResponseEntity<java.util.Map<String, Object>> getCompaniesPage(
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "10") int size) {
        return ResponseEntity.ok(companyService.getCompaniesPage(page, size));
    }

    /**
     * 根据ID获取公司
     */
    @GetMapping("/{id}")
    public ResponseEntity<Company> getCompanyById(@PathVariable String id) {
        return companyService.getCompanyById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * 获取公司岗位数量统计
     */
    @GetMapping("/stats")
    public ResponseEntity<List<StatsDTO>> getCompanyPositionCount(@RequestParam(defaultValue = "10") int limit) {
        return ResponseEntity.ok(companyService.getCompanyPositionCount(limit));
    }

    /**
     * 创建公司
     */
    @PostMapping
    public ResponseEntity<Company> createCompany(@RequestBody Company company) {
        return ResponseEntity.ok(companyService.createCompany(company));
    }

    /**
     * 删除公司
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteCompany(@PathVariable String id) {
        companyService.deleteCompany(id);
        return ResponseEntity.noContent().build();
    }
}