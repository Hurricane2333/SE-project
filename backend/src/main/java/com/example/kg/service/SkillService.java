package com.example.kg.service;

import com.example.kg.dto.StatsDTO;
import com.example.kg.entity.Skill;
import com.example.kg.repository.SkillRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

/**
 * 技能服务层
 */
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional("transactionManager")
public class SkillService {

    private final SkillRepository skillRepository;

    /**
     * 获取所有技能
     */
    public List<Skill> getAllSkills() {
        return skillRepository.findAll();
    }

    /**
     * 分页获取技能
     */
    public java.util.Map<String, Object> getSkillsPage(int page, int size) {
        int skip = (page - 1) * size;
        List<Skill> data = skillRepository.findAllWithPagination(skip, size);
        long total = skillRepository.countAll();
        return java.util.Map.of("data", data, "total", total);
    }

    /**
     * 根据ID获取技能
     */
    public Optional<Skill> getSkillById(String id) {
        return skillRepository.findById(id);
    }

    /**
     * 获取技能使用频率统计
     */
    public List<StatsDTO> getSkillFrequency(int limit) {
        return skillRepository.getSkillFrequency().stream()
                .limit(limit)
                .collect(Collectors.toList());
    }

    /**
     * 创建技能
     */
    public Skill createSkill(Skill skill) {
        return skillRepository.save(skill);
    }

    /**
     * 删除技能
     */
    public void deleteSkill(String id) {
        skillRepository.deleteById(id);
    }

    /**
     * 统计技能数量
     */
    public long count() {
        return skillRepository.count();
    }
}