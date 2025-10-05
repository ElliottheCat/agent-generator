<template>
  <div class="templates">
    <div class="templates-header">
      <h1>Agent Templates</h1>
      <p>Reusable agent configurations for common research tasks</p>
    </div>
    
    <div class="templates-grid">
      <el-card
        v-for="template in templates"
        :key="template.id"
        class="template-card"
        shadow="hover"
      >
        <template #header>
          <div class="template-header">
            <h3>{{ template.name }}</h3>
            <el-tag type="success">Template</el-tag>
          </div>
        </template>
        
        <div class="template-content">
          <p>{{ template.description }}</p>
          
          <div class="template-details">
            <div class="detail-item">
              <strong>Modalities:</strong>
              <el-tag
                v-for="modality in template.spec.modalities"
                :key="modality"
                size="small"
                class="modality-tag"
              >
                {{ modality }}
              </el-tag>
            </div>
            
            <div class="detail-item">
              <strong>Tasks:</strong> {{ template.spec.tasks.length }} configured
            </div>
            
            <div class="detail-item">
              <strong>Created:</strong> {{ formatDate(template.created_at) }}
            </div>
          </div>
          
          <div class="template-actions">
            <el-button type="primary" @click="useTemplate(template)">
              Use Template
            </el-button>
            <el-button @click="viewTemplate(template)">
              View Details
            </el-button>
          </div>
        </div>
      </el-card>
    </div>
    
    <div v-if="templates.length === 0" class="empty-state">
      <el-empty description="No templates available yet">
        <el-button type="primary" @click="$router.push('/create')">
          Create First Agent
        </el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import type { AgentTemplate } from '@/types';
import { templatesApi } from '@/services/api';

const router = useRouter();
const templates = ref<AgentTemplate[]>([]);

const loadTemplates = async () => {
  try {
    templates.value = await templatesApi.list();
  } catch (error) {
    console.error('Failed to load templates:', error);
    ElMessage.error('Failed to load templates');
  }
};

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString();
};

const useTemplate = (template: AgentTemplate) => {
  // Navigate to create page with template pre-filled
  router.push({
    path: '/create',
    query: { template: template.id }
  });
};

const viewTemplate = (template: AgentTemplate) => {
  // Show template details in a dialog or navigate to detail page
  ElMessage.info('Template details view coming soon!');
};

onMounted(() => {
  loadTemplates();
});
</script>

<style scoped>
.templates {
  padding: 20px;
}

.templates-header {
  text-align: center;
  margin-bottom: 30px;
}

.templates-header h1 {
  margin: 0 0 10px 0;
  color: #303133;
}

.templates-header p {
  margin: 0;
  color: #606266;
  font-size: 16px;
}

.templates-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.template-card {
  height: fit-content;
}

.template-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.template-header h3 {
  margin: 0;
  color: #303133;
}

.template-content p {
  color: #606266;
  margin-bottom: 20px;
  line-height: 1.6;
}

.template-details {
  margin-bottom: 20px;
}

.detail-item {
  margin-bottom: 10px;
  font-size: 14px;
}

.detail-item strong {
  color: #303133;
  margin-right: 8px;
}

.modality-tag {
  margin-right: 5px;
  margin-bottom: 5px;
}

.template-actions {
  display: flex;
  gap: 10px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
}

@media (max-width: 768px) {
  .templates-grid {
    grid-template-columns: 1fr;
  }
  
  .template-actions {
    flex-direction: column;
  }
}
</style>