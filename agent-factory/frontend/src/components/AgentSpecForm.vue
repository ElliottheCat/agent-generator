<template>
  <div class="agent-spec-form">
    <el-card class="form-card">
      <template #header>
        <h2>Create New Research Agent</h2>
        <p>Describe your research goal and we'll build a custom agent for you</p>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" label-width="140px">
        <!-- Basic Info -->
        <el-form-item label="Project Title" prop="title">
          <el-input v-model="form.title" placeholder="e.g., HbA1c Cohort Explorer" />
        </el-form-item>

        <el-form-item label="Requester" prop="requester">
          <el-input v-model="form.requester" placeholder="e.g., UCLA Endocrinology Lab" />
        </el-form-item>

        <!-- Data Modalities -->
        <el-form-item label="Data Types" prop="modalities">
          <el-checkbox-group v-model="form.modalities">
            <el-checkbox label="EHR_tables">EHR Tables</el-checkbox>
            <el-checkbox label="imaging">Medical Imaging</el-checkbox>
            <el-checkbox label="genomics">Genomics Data</el-checkbox>
            <el-checkbox label="literature">Literature/PubMed</el-checkbox>
          </el-checkbox-group>
        </el-form-item>

        <!-- Tasks -->
        <el-form-item label="Tasks" prop="tasks">
          <div class="task-input">
            <el-input
              v-model="newTask"
              placeholder="Add a task (e.g., Clean EHR CSVs and de-identify PHI)"
              @keyup.enter="addTask"
            />
            <el-button @click="addTask" type="primary">Add</el-button>
          </div>
          <el-tag
            v-for="(task, index) in form.tasks"
            :key="index"
            closable
            @close="removeTask(index)"
            class="task-tag"
          >
            {{ task }}
          </el-tag>
        </el-form-item>

        <!-- Expected Outputs -->
        <el-form-item label="Expected Outputs" prop="outputs">
          <div class="output-input">
            <el-input
              v-model="newOutput"
              placeholder="Add expected output (e.g., cohort_table.csv)"
              @keyup.enter="addOutput"
            />
            <el-button @click="addOutput" type="primary">Add</el-button>
          </div>
          <el-tag
            v-for="(output, index) in form.outputs"
            :key="index"
            closable
            @close="removeOutput(index)"
            class="output-tag"
          >
            {{ output }}
          </el-tag>
        </el-form-item>

        <!-- Compliance -->
        <el-form-item label="Compliance" prop="compliance">
          <el-checkbox-group v-model="form.compliance">
            <el-checkbox label="HIPAA">HIPAA Compliance</el-checkbox>
            <el-checkbox label="deid_text">Text De-identification</el-checkbox>
            <el-checkbox label="audit_logs">Audit Logging</el-checkbox>
          </el-checkbox-group>
        </el-form-item>

        <!-- Preferences -->
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="Latency" prop="preferences.latency">
              <el-select v-model="form.preferences.latency" placeholder="Select latency preference">
                <el-option label="Low (Fast)" value="low" />
                <el-option label="Medium" value="medium" />
                <el-option label="High (Thorough)" value="high" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="Budget" prop="preferences.budget">
              <el-select v-model="form.preferences.budget" placeholder="Select budget preference">
                <el-option label="Low Cost" value="low" />
                <el-option label="Medium Cost" value="med" />
                <el-option label="High Performance" value="high" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <!-- Submit -->
        <el-form-item>
          <el-button type="primary" @click="submitForm" :loading="loading" size="large">
            Create Agent
          </el-button>
          <el-button @click="resetForm">Reset</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue';
import { ElMessage } from 'element-plus';
import type { FormInstance, FormRules } from 'element-plus';
import type { AgentSpec } from '@/types';
import { projectsApi } from '@/services/api';

const emit = defineEmits<{
  projectCreated: [project: any];
}>();

const formRef = ref<FormInstance>();
const loading = ref(false);
const newTask = ref('');
const newOutput = ref('');

const form = reactive<AgentSpec>({
  title: '',
  requester: '',
  modalities: [],
  tasks: [],
  outputs: [],
  compliance: [],
  preferences: {
    latency: 'medium',
    budget: 'med'
  }
});

const rules: FormRules = {
  title: [{ required: true, message: 'Please enter project title', trigger: 'blur' }],
  requester: [{ required: true, message: 'Please enter requester', trigger: 'blur' }],
  modalities: [{ required: true, message: 'Please select at least one data type', trigger: 'change' }],
  tasks: [{ required: true, message: 'Please add at least one task', trigger: 'change' }],
};

const addTask = () => {
  if (newTask.value.trim()) {
    form.tasks.push(newTask.value.trim());
    newTask.value = '';
  }
};

const removeTask = (index: number) => {
  form.tasks.splice(index, 1);
};

const addOutput = () => {
  if (newOutput.value.trim()) {
    form.outputs.push(newOutput.value.trim());
    newOutput.value = '';
  }
};

const removeOutput = (index: number) => {
  form.outputs.splice(index, 1);
};

const submitForm = async () => {
  if (!formRef.value) return;
  
  try {
    await formRef.value.validate();
    loading.value = true;
    
    const project = await projectsApi.create(form);
    
    ElMessage.success('Project created successfully!');
    emit('projectCreated', project);
    resetForm();
    
  } catch (error) {
    console.error('Failed to create project:', error);
    ElMessage.error('Failed to create project');
  } finally {
    loading.value = false;
  }
};

const resetForm = () => {
  if (formRef.value) {
    formRef.value.resetFields();
  }
  Object.assign(form, {
    title: '',
    requester: '',
    modalities: [],
    tasks: [],
    outputs: [],
    compliance: [],
    preferences: {
      latency: 'medium',
      budget: 'med'
    }
  });
};
</script>

<style scoped>
.agent-spec-form {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.form-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.task-input, .output-input {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
}

.task-tag, .output-tag {
  margin: 2px;
}

.el-form-item {
  margin-bottom: 22px;
}
</style>