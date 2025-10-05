<template>
  <div class="project-spec">
    <el-descriptions title="Project Specification" :column="2" border>
      <el-descriptions-item label="Title">{{ spec.title }}</el-descriptions-item>
      <el-descriptions-item label="Requester">{{ spec.requester }}</el-descriptions-item>
      <el-descriptions-item label="Modalities">
        <el-tag v-for="modality in spec.modalities" :key="modality" class="tag">
          {{ modality }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="Compliance">
        <el-tag v-for="comp in spec.compliance" :key="comp" type="warning" class="tag">
          {{ comp }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="Tasks" :span="2">
        <ul>
          <li v-for="task in spec.tasks" :key="task">{{ task }}</li>
        </ul>
      </el-descriptions-item>
      <el-descriptions-item label="Expected Outputs" :span="2">
        <el-tag v-for="output in spec.outputs" :key="output" type="success" class="tag">
          {{ output }}
        </el-tag>
      </el-descriptions-item>
    </el-descriptions>
  </div>
</template>

<script setup lang="ts">
import type { AgentSpec } from '@/types';

defineProps<{
  spec: AgentSpec;
}>();
</script>

<style scoped>
.tag {
  margin-right: 8px;
  margin-bottom: 4px;
}
</style>