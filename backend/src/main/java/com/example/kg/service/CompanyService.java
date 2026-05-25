package com.example.kg.service;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.Company;
import com.example.kg.repository.CompanyRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

/**
 * 公司服务层
 */
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional("transactionManager")
public class CompanyService {

    private final CompanyRepository companyRepository;

    /**
     * 获取所有公司
     */
    public List<Company> getAllCompanies() {
        return companyRepository.findAll();
    }

    /**
     * 分页获取公司
     */
    public java.util.Map<String, Object> getCompaniesPage(int page, int size) {
        int skip = (page - 1) * size;
        List<Company> data = companyRepository.findAllWithPagination(skip, size);
        long total = companyRepository.countAll();
        return java.util.Map.of("data", data, "total", total);
    }

    /**
     * 根据ID获取公司
     */
    public Optional<Company> getCompanyById(String id) {
        return companyRepository.findById(id);
    }

    /**
     * 获取公司岗位数量统计
     */
    public List<StatsDTO> getCompanyPositionCount(int limit) {
        return companyRepository.getCompanyPositionCount().stream()
                .limit(limit)
                .collect(Collectors.toList());
    }

    /**
     * 创建公司
     */
    public Company createCompany(Company company) {
        return companyRepository.save(company);
    }

    /**
     * 删除公司
     */
    public void deleteCompany(String id) {
        companyRepository.deleteById(id);
    }

    /**
     * 统计公司数量
     */
    public long count() {
        return companyRepository.count();
    }
}