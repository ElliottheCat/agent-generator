<template>
  <div class="project-dashboard">
    <el-row :gutter="20">
      <!-- Project List -->
      <el-col :span="8">
        <el-card class="project-list">
          <template #header>
            <div class="card-header">
              <span>Projects</span>
              <el-button @click="refreshProjects" :icon="Refresh" circle />
            </div>
          </template>
          
          <div v-if="projects.length === 0" class="empty-state">
            <el-empty description="No projects yet" />
          </div>
          
          <div v-else class="project-items">
            <div
              v-for="project in projects"
              :key="project.id"
              class="project-item"
              :class="{ active: selectedProject?.id === project.id }"
              @click="selectProject(project)"
            >
              <div class="project-info">
                <h4>{{ project.name }}</h4>
                <p>{{ project.spec.requester }}</p>
                <el-tag :type="getStatusType(project.status)" size="small">
                  {{ project.status }}
                </el-tag>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Project Details -->
      <el-col :span="16">
        <div v-if="!selectedProject" class="no-selection">
          <el-empty description="Select a project to view details" />
        </div>
        
        <div v-else class="project-details">
          <!-- Project Header -->
          <el-card class="project-header">
            <div class="header-content">
              <div>
                <h2>{{ selectedProject.name }}</h2>
                <p>{{ selectedProject.spec.requester }}</p>
                <el-tag :type="getStatusType(selectedProject.status)">
                  {{ selectedProject.status }}
                </el-tag>
              </div>
              <div class="actions">
                <el-button
                  v-if="selectedProject.status === 'created'"
                  @click="generateAgent"
                  type="primary"
                  :loading="generating"
                >
                  Generate Agent
                </el-button>
                <el-button
                  v-if="selectedProject.status === 'ready'"
                  @click="showRunDialog = true"
                  type="success"
                >
                  Run Agent
                </el-button>
              </div>
            </div>
          </el-card>

          <!-- Project Tabs -->
          <el-tabs v-model="activeTab" class="project-tabs">
            <el-tab-pane label="Specification" name="spec">
              <ProjectSpec :spec="selectedProject.spec" />
            </el-tab-pane>
            
            <el-tab-pane label="Plan Graph" name="graph" v-if="planGraph">
              <PlanGraphViewer :graph="planGraph" />
            </el-tab-pane>
            
            <el-tab-pane label="Generated Code" name="code" v-if="generatedCode">
              <CodeViewer :code="generatedCode" />
            </el-tab-pane>
            
            <el-tab-pane label="Chat with Agent" name="chat" v-if="selectedProject.status === 'ready' || selectedProject.status === 'completed'">
              <AgentChat :project="selectedProject" />
            </el-tab-pane>
            
            <el-tab-pane label="Execution" name="execution" v-if="selectedProject.status !== 'created'">
              <ExecutionPanel :project="selectedProject" @run="runAgent" />
            </el-tab-pane>
          </el-tabs>
        </div>
      </el-col>
    </el-row>

    <!-- Run Dialog -->
    <el-dialog v-model="showRunDialog" title="Run Agent" width="600px">
      <el-form :model="runForm">
        <el-form-item label="Query">
          <el-input
            v-model="runForm.query"
            type="textarea"
            :rows="4"
            placeholder="Enter your research question..."
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showRunDialog = false">Cancel</el-button>
        <el-button type="primary" @click="executeRun" :loading="running">
          Execute
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Refresh } from '@element-plus/icons-vue';
import type { Project, PlanGraph } from '@/types';
import { projectsApi } from '@/services/api';
import ProjectSpec from './ProjectSpec.vue';
import PlanGraphViewer from './PlanGraphViewer.vue';
import CodeViewer from './CodeViewer.vue';
import ExecutionPanel from './ExecutionPanel.vue';
import AgentChat from './AgentChat.vue';

const projects = ref<Project[]>([]);
const selectedProject = ref<Project | null>(null);
const activeTab = ref('spec');
const generating = ref(false);
const running = ref(false);
const showRunDialog = ref(false);
const planGraph = ref<PlanGraph | null>(null);
const generatedCode = ref<string>('');

const runForm = reactive({
  query: ''
});

const getStatusType = (status: string) => {
  const statusMap: Record<string, string> = {
    created: 'info',
    generating: 'warning',
    ready: 'success',
    running: 'warning',
    completed: 'success',
    failed: 'danger'
  };
  return statusMap[status] || 'info';
};

const refreshProjects = async () => {
  try {
    projects.value = await projectsApi.list();
  } catch (error) {
    console.error('Failed to load projects:', error);
    ElMessage.error('Failed to load projects');
  }
};

const selectProject = (project: Project) => {
  selectedProject.value = project;
  activeTab.value = 'spec';
};

const generateAgent = async () => {
  if (!selectedProject.value) return;
  
  try {
    generating.value = true;
    const result = await projectsApi.generate(selectedProject.value.id);
    
    selectedProject.value = result.project;
    planGraph.value = result.template.plan_graph;
    generatedCode.value = result.template.code;
    
    // Update project in list
    const index = projects.value.findIndex(p => p.id === selectedProject.value!.id);
    if (index !== -1) {
      projects.value[index] = selectedProject.value;
    }
    
    ElMessage.success('Agent generated successfully!');
    activeTab.value = 'graph';
    
  } catch (error) {
    console.error('Failed to generate agent:', error);
    ElMessage.error('Failed to generate agent');
  } finally {
    generating.value = false;
  }
};

const executeRun = async () => {
  if (!selectedProject.value || !runForm.query.trim()) return;
  
  try {
    running.value = true;
    const result = await projectsApi.run(selectedProject.value.id, runForm.query);
    
    ElMessage.success('Agent executed successfully!');
    showRunDialog.value = false;
    runForm.query = '';
    activeTab.value = 'execution';
    
    // Refresh project status
    await refreshProjects();
    
  } catch (error) {
    console.error('Failed to run agent:', error);
    ElMessage.error('Failed to run agent');
  } finally {
    running.value = false;
  }
};

const runAgent = (query: string) => {
  runForm.query = query;
  executeRun();
};

onMounted(() => {
  refreshProjects();
});
</script>

<style scoped>
.project-dashboard {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.project-items {
  max-height: 600px;
  overflow-y: auto;
}

.project-item {
  padding: 15px;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.project-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
}

.project-item.active {
  border-color: #409eff;
  background-color: #f0f9ff;
}

.project-info h4 {
  margin: 0 0 5px 0;
  color: #303133;
}

.project-info p {
  margin: 0 0 8px 0;
  color: #606266;
  font-size: 14px;
}

.no-selection {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 400px;
}

.project-header {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.header-content h2 {
  margin: 0 0 5px 0;
}

.header-content p {
  margin: 0 0 10px 0;
  color: #606266;
}

.project-tabs {
  background: white;
  border-radius: 8px;
  padding: 20px;
}
</style>