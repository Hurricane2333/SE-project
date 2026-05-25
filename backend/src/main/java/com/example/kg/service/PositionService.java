package com.example.kg.service;

import com.example.kg.dto.PositionRecommendationDTO;
import com.example.kg.entity.Position;
import com.example.kg.repository.PositionRepository;
import com.example.kg.repository.PositionRepositoryCustom;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * 岗位服务层
 */
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional("transactionManager")
public class PositionService {

    private final PositionRepository positionRepository;
    private final PositionRepositoryCustom positionRepositoryCustom;

    /**
     * 获取所有岗位
     */
    public List<Position> getAllPositions() {
        return positionRepository.findAll();
    }

    /**
     * 分页获取岗位
     */
    public List<Position> getPositionsByPage(int page, int size) {
        int skip = (page - 1) * size;
        return positionRepository.findAllWithPagination(skip, size);
    }

    /**
     * 获取总页数
     */
    public long getTotalCount() {
        return positionRepository.countAll();
    }

    /**
     * 根据ID获取岗位
     */
    public Optional<Position> getPositionById(String id) {
        return positionRepository.findById(id);
    }

    /**
     * 根据名称搜索岗位
     */
    public List<Position> searchByName(String name) {
        return positionRepository.findByNameContaining(name);
    }

    /**
     * 根据层级获取岗位
     */
    public List<Position> getByLevel(String level) {
        return positionRepository.findByLevel(level);
    }

    /**
     * 根据城市获取岗位
     */
    public List<Position> getByCity(String cityName) {
        return positionRepository.findByCityName(cityName);
    }

    /**
     * 根据技能获取岗位
     */
    public List<Position> getBySkill(String skillName) {
        return positionRepository.findBySkillName(skillName);
    }

    /**
     * 获取岗位晋升路径
     */
    public List<Position> getPromotionTargets(String positionName) {
        return positionRepository.findPromotionTargets(positionName);
    }

    /**
     * 创建岗位
     */
    public Position createPosition(Position position) {
        return positionRepository.save(position);
    }

    /**
     * 更新岗位
     */
    public Position updatePosition(String id, Position position) {
        Position existing = positionRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Position not found with id: " + id));
        existing.setName(position.getName());
        existing.setNameCn(position.getNameCn());
        existing.setSalaryText(position.getSalaryText());
        existing.setSalaryMin(position.getSalaryMin());
        existing.setSalaryMax(position.getSalaryMax());
        existing.setCity(position.getCity());
        existing.setWorkingExp(position.getWorkingExp());
        existing.setEduLevel(position.getEduLevel());
        existing.setLevel(position.getLevel());
        existing.setBasePosition(position.getBasePosition());
        existing.setPromotionPath(position.getPromotionPath());
        return positionRepository.save(existing);
    }

    /**
     * 删除岗位
     */
    public void deletePosition(String id) {
        positionRepository.deleteById(id);
    }

    /**
     * 统计岗位数量
     */
    public long count() {
        return positionRepository.count();
    }

    /**
     * 职位推荐：根据技能、城市、薪资要求匹配合适岗位（使用Jaccard计算匹配度）
     */
    public Map<String, Object> recommendPositions(
            List<String> skills,
            String city,
            Double minSalary,
            int page,
            int size) {
        int skip = (page - 1) * size;
        List<PositionRecommendationDTO> dtoList = positionRepositoryCustom.recommendPositionsWithScore(
                skills, city, minSalary, skip, size);
        long total = positionRepository.countRecommendPositions(
                skills, city, minSalary);
        
        return Map.of(
                "data", dtoList,
                "total", total,
                "page", page,
                "pageSize", size);
    }

    /**
     * 获取岗位职业路径
     */
    public List<List<Position>> getCareerPath(String positionId) {
        return positionRepository.getCareerPath(positionId);
    }
}