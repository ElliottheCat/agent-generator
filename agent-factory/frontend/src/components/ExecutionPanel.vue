<template>
  <div class="execution-panel">
    <h3>Agent Execution</h3>
    
    <el-form @submit.prevent="runQuery">
      <el-form-item label="Query">
        <el-input
          v-model="query"
          type="textarea"
          :rows="3"
          placeholder="Enter your research question..."
        />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="runQuery" :loading="loading">
          Run Query
        </el-button>
      </el-form-item>
    </el-form>

    <div v-if="results.length > 0" class="results">
      <h4>Execution Results</h4>
      <div v-for="(result, index) in results" :key="index" class="result-item">
        <el-card>
          <template #header>
            <div class="result-header">
              <span><strong>Query:</strong> {{ result.query }}</span>
              <el-tag type="success">{{ result.execution_time }}</el-tag>
            </div>
          </template>
          <p><strong>Response:</strong> {{ result.response }}</p>
          <div v-if="result.artifacts.length > 0">
            <strong>Artifacts:</strong>
            <el-tag v-for="artifact in result.artifacts" :key="artifact" class="artifact-tag">
              {{ artifact }}
            </el-tag>
          </div>
          <p><strong>Cost:</strong> {{ result.cost }}</p>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import type { Project, ExecutionResult } from '@/types';

const props = defineProps<{
  project: Project;
}>();

const emit = defineEmits<{
  run: [query: string];
}>();

const query = ref('');
const loading = ref(false);
const results = ref<ExecutionResult[]>([]);

const runQuery = () => {
  if (query.value.trim()) {
    emit('run', query.value);
    query.value = '';
  }
};
</script>

<style scoped>
.result-item {
  margin-bottom: 15px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.artifact-tag {
  margin-right: 5px;
}
</style>