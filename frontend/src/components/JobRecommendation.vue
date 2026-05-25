<template>
  <div class="job-recommendation">
    <h2>职位推荐</h2>
    
    <div class="filter-section">
      <div class="filter-item">
        <label>选择技能（多选）</label>
        <div class="skill-select">
          <el-select
            v-model="selectedSkills"
            multiple
            filterable
            remote
            placeholder="请输入技能名称搜索"
            :remote-method="searchSkills"
            :loading="skillLoading"
            style="width: 100%"
          >
            <el-option
              v-for="skill in filteredSkills"
              :key="skill.id"
              :label="skill.id"
              :value="skill.id"
            />
          </el-select>
        </div>
      </div>

      <div class="filter-item">
        <label>选择城市（可选）</label>
        <el-select
          v-model="selectedCity"
          filterable
          remote
          placeholder="请输入城市名称搜索"
          :remote-method="searchCities"
          :loading="cityLoading"
          clearable
          style="width: 100%"
        >
          <el-option
            v-for="city in filteredCities"
            :key="city.id"
            :label="city.id"
            :value="city.id"
          />
        </el-select>
      </div>

      <div class="filter-item">
        <label>最低薪资要求（可选，单位：K）</label>
        <el-input-number v-model="minSalary" :min="0" :max="100" placeholder="最低薪资" style="width: 50%" />
      </div>

      <div class="filter-item">
        <el-button type="primary" @click="searchRecommendations" :loading="loading">
          搜索推荐
        </el-button>
      </div>
    </div>
    
    <div class="results-section" v-if="recommendations.length > 0">
      <h3>推荐结果（共 {{ total }} 个）</h3>
      <el-card
        v-for="item in recommendations"
        :key="item.position.id"
        class="position-card"
      >
        <div class="position-header">
          <h4>{{ item.position.nameCn || item.position.name }}</h4>
          <div class="header-right">
            <el-tag type="success" class="match-score">
              匹配度: {{ (item.matchScore * 100).toFixed(1) }}%
            </el-tag>
            <span class="salary">{{ item.position.salaryText }}</span>
            <el-button
              v-if="item.position.detailUrl"
              type="primary"
              size="small"
              @click="openPositionDetail(item.position)"
            >
              查看详情
            </el-button>
          </div>
        </div>
        <div class="position-info">
          <span><i class="el-icon-location-outline"></i> {{ item.position.cityDisplay || item.position.city }}</span>
          <span><i class="el-icon-s-company"></i> {{ item.position.companyName }}</span>
          <span><i class="el-icon-bank-card"></i> {{ item.position.workingExp }}</span>
          <span><i class="el-icon-reading"></i> {{ item.position.eduLevel }}</span>
        </div>
        <div class="skills-section" v-if="item.matchedSkills?.length || item.missingSkills?.length">
          <div class="matched-skills" v-if="item.matchedSkills && item.matchedSkills.length > 0">
            <span class="skills-label">已匹配：</span>
            <el-tag
              v-for="skill in item.matchedSkills"
              :key="skill"
              type="success"
              size="small"
              class="skill-tag"
            >
              {{ skill }}
            </el-tag>
          </div>
          <div class="missing-skills" v-if="item.missingSkills && item.missingSkills.length > 0">
            <span class="skills-label">还需学习：</span>
            <el-tag
              v-for="skill in item.missingSkills"
              :key="skill"
              type="warning"
              size="small"
              class="skill-tag"
            >
              {{ skill }}
            </el-tag>
          </div>
        </div>
        <div class="position-footer">
          <span class="company-type">{{ item.position.companyType }}</span>
          <span class="company-scale">{{ item.position.companyScale }}</span>
        </div>
      </el-card>
      
      <el-pagination
        v-if="total > pageSize"
        :current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="handlePageChange"
      />
    </div>
    
    <div class="empty-state" v-else-if="searched">
      <el-empty description="没有找到匹配的岗位" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { positionApi, skillApi, cityApi } from '../api/api'

const selectedSkills = ref([])
const selectedCity = ref('')
const minSalary = ref(null)
const skills = ref([])
const cities = ref([])
const filteredSkills = ref([])
const filteredCities = ref([])
const recommendations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const loading = ref(false)
const searched = ref(false)
const skillLoading = ref(false)
const cityLoading = ref(false)

const loadSkills = async () => {
  try {
    const response = await skillApi.getAll()
    skills.value = response.data
    filteredSkills.value = response.data
  } catch (error) {
    console.error('加载技能失败:', error)
  }
}

const loadCities = async () => {
  try {
    const response = await cityApi.getAll()
    cities.value = response.data
    filteredCities.value = response.data
  } catch (error) {
    console.error('加载城市失败:', error)
  }
}

const searchSkills = (query) => {
  if (!query) {
    filteredSkills.value = skills.value
    return
  }
  skillLoading.value = true
  setTimeout(() => {
    const queryLower = query.toLowerCase()
    filteredSkills.value = skills.value.filter(skill =>
      skill.id.toLowerCase().includes(queryLower)
    )
    skillLoading.value = false
  }, 200)
}

const searchCities = (query) => {
  if (!query) {
    filteredCities.value = cities.value
    return
  }
  cityLoading.value = true
  setTimeout(() => {
    const queryLower = query.toLowerCase()
    filteredCities.value = cities.value.filter(city =>
      city.id.toLowerCase().includes(queryLower)
    )
    cityLoading.value = false
  }, 200)
}

const searchRecommendations = async () => {
  if (selectedSkills.value.length === 0) {
    alert('请至少选择一个技能')
    return
  }

  loading.value = true
  searched.value = true
  try {
    const params = {
      skills: selectedSkills.value,
      page: currentPage.value,
      size: pageSize.value
    }
    if (selectedCity.value) {
      params.city = selectedCity.value
    }
    if (minSalary.value !== null) {
      params.minSalary = minSalary.value
    }

    const response = await positionApi.recommend(params)
    recommendations.value = response.data.data
    total.value = response.data.total
  } catch (error) {
    console.error('搜索推荐失败:', error)
    recommendations.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handlePageChange = (page) => {
  currentPage.value = page
  searchRecommendations()
}

const openPositionDetail = (position) => {
  if (position.detailUrl) {
    window.open(position.detailUrl, '_blank')
  }
}

onMounted(() => {
  loadSkills()
  loadCities()
})
</script>

<style scoped>
.job-recommendation {
  padding: 20px;
}

.filter-section {
  background: #f5f7fa;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.filter-item {
  margin-bottom: 15px;
}

.filter-item label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.salary-range {
  display: flex;
  align-items: center;
}

.results-section {
  margin-top: 20px;
}

.position-card {
  margin-bottom: 15px;
}

.position-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  flex-wrap: wrap;
  gap: 10px;
}

.position-header h4 {
  margin: 0;
  color: #303133;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.match-score {
  font-weight: 500;
}

.salary {
  color: #f56c6c;
  font-weight: bold;
  font-size: 16px;
}

.position-info {
  display: flex;
  gap: 20px;
  color: #606266;
  font-size: 14px;
}

.position-info span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.skills-section {
  margin-top: 12px;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
}

.matched-skills, .missing-skills {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.matched-skills:last-child, .missing-skills:last-child {
  margin-bottom: 0;
}

.skills-label {
  font-size: 13px;
  font-weight: 500;
  color: #606266;
}

.skill-tag {
  margin-right: 4px;
}

.position-footer {
  margin-top: 10px;
  display: flex;
  gap: 10px;
}

.company-type, .company-scale {
  font-size: 12px;
  color: #909399;
  background: #f0f2f5;
  padding: 2px 8px;
  border-radius: 4px;
}

.empty-state {
  margin-top: 40px;
}
</style>
