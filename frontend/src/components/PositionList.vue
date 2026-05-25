<template>
  <div class="position-list">
    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索岗位名称" 
        class="search-input"
        @keyup.enter="handleSearch"
      >
        <template #append>
          <el-button @click="handleSearch">
            <el-icon><Search /></el-icon>
          </el-button>
        </template>
      </el-input>
      
    </div>

    <el-table :data="positions" border class="table">
      <el-table-column prop="name" label="岗位名称" width="200" />
      <el-table-column prop="companyName" label="公司" width="180" />
      <el-table-column prop="city" label="城市" width="100" />
      <el-table-column prop="salaryText" label="薪资" width="120" />
      <el-table-column prop="level" label="层级" width="100" />
      <el-table-column prop="workingExp" label="经验要求" width="120" />
      <el-table-column prop="eduLevel" label="学历要求" width="100" />
    </el-table>

    <el-pagination 
      :total="total" 
      :page-size="pageSize" 
      :current-page="currentPage"
      @current-change="handlePageChange"
      layout="total, prev, pager, next, jumper"
    />

    <!-- 添加/编辑弹窗 -->
    <el-dialog :title="isEdit ? '编辑岗位' : '添加岗位'" :visible.sync="showAddDialog">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="岗位名称">
          <el-input v-model="formData.name" />
        </el-form-item>
        <el-form-item label="薪资">
          <el-input v-model="formData.salaryText" />
        </el-form-item>
        <el-form-item label="城市">
          <el-input v-model="formData.city" />
        </el-form-item>
        <el-form-item label="层级">
          <el-select v-model="formData.level">
            <el-option label="初级" value="junior" />
            <el-option label="中级" value="mid" />
            <el-option label="高级" value="senior" />
            <el-option label="专家" value="expert" />
          </el-select>
        </el-form-item>
        <el-form-item label="经验要求">
          <el-input v-model="formData.workingExp" />
        </el-form-item>
        <el-form-item label="学历要求">
          <el-input v-model="formData.eduLevel" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="savePosition">保存</el-button>
      </div>
    </el-dialog>

    <!-- 详情弹窗 -->
    <el-dialog title="岗位详情" :visible.sync="showDetailDialog">
      <el-descriptions :column="2" :data="selectedPosition">
        <el-descriptions-item label="岗位名称">{{ selectedPosition.name }}</el-descriptions-item>
        <el-descriptions-item label="公司">{{ selectedPosition.companyName }}</el-descriptions-item>
        <el-descriptions-item label="城市">{{ selectedPosition.city }}</el-descriptions-item>
        <el-descriptions-item label="薪资">{{ selectedPosition.salaryText }}</el-descriptions-item>
        <el-descriptions-item label="层级">{{ selectedPosition.level }}</el-descriptions-item>
        <el-descriptions-item label="经验要求">{{ selectedPosition.workingExp }}</el-descriptions-item>
        <el-descriptions-item label="学历要求">{{ selectedPosition.eduLevel }}</el-descriptions-item>
        <el-descriptions-item label="晋升路径">{{ selectedPosition.promotionPath }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Search, Plus } from '@element-plus/icons-vue';
import { positionApi } from '../api/api';

const searchText = ref('');
const positions = ref([]);
const total = ref(0);
const pageSize = ref(10);
const currentPage = ref(1);
const showAddDialog = ref(false);
const showDetailDialog = ref(false);
const isEdit = ref(false);
const formData = ref({});
const selectedPosition = ref({});

const loadPositions = async () => {
  try {
    const response = await positionApi.getPage(currentPage.value, pageSize.value);
    positions.value = response.data.data;
    total.value = response.data.total;
  } catch (error) {
    console.error('加载岗位失败:', error);
  }
};

const handleSearch = async () => {
  if (!searchText.value) {
    currentPage.value = 1;
    loadPositions();
    return;
  }
  try {
    const response = await positionApi.search(searchText.value);
    positions.value = response.data;
    total.value = response.data.length;
  } catch (error) {
    console.error('搜索失败:', error);
  }
};

const handlePageChange = (page) => {
  currentPage.value = page;
  loadPositions();
};

const showDetail = (row) => {
  selectedPosition.value = row;
  showDetailDialog.value = true;
};

const editPosition = (row) => {
  isEdit.value = true;
  formData.value = { ...row };
  showAddDialog.value = true;
};

const savePosition = async () => {
  try {
    if (isEdit.value) {
      await positionApi.update(formData.value.id, formData.value);
    } else {
      await positionApi.create(formData.value);
    }
    showAddDialog.value = false;
    loadPositions();
  } catch (error) {
    console.error('保存失败:', error);
  }
};

const deletePosition = async (id) => {
  try {
    await positionApi.delete(id);
    loadPositions();
  } catch (error) {
    console.error('删除失败:', error);
  }
};

onMounted(() => {
  loadPositions();
});
</script>

<style scoped>
.position-list {
  padding: 10px;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-input {
  flex: 1;
  max-width: 300px;
}

.table {
  margin-bottom: 20px;
}
</style>