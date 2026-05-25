package com.example.kg.service;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.City;
import com.example.kg.repository.CityRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

/**
 * 城市服务层
 */
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional("transactionManager")
public class CityService {

    private final CityRepository cityRepository;

    /**
     * 获取所有城市
     */
    public List<City> getAllCities() {
        return cityRepository.findAll();
    }

    /**
     * 分页获取城市
     */
    public java.util.Map<String, Object> getCitiesPage(int page, int size) {
        int skip = (page - 1) * size;
        List<City> data = cityRepository.findAllWithPagination(skip, size);
        long total = cityRepository.countAll();
        return java.util.Map.of("data", data, "total", total);
    }

    /**
     * 根据ID获取城市
     */
    public Optional<City> getCityById(String id) {
        return cityRepository.findById(id);
    }

    /**
     * 获取城市岗位数量统计
     */
    public List<StatsDTO> getCityPositionCount() {
        return cityRepository.getCityPositionCount();
    }

    /**
     * 创建城市
     */
    public City createCity(City city) {
        return cityRepository.save(city);
    }

    /**
     * 删除城市
     */
    public void deleteCity(String id) {
        cityRepository.deleteById(id);
    }

    /**
     * 统计城市数量
     */
    public long count() {
        return cityRepository.count();
    }
}