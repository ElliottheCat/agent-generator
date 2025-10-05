<template>
  <div class="plan-graph">
    <h3>Agent Plan Graph</h3>
    <div class="graph-container">
      <div class="nodes">
        <div v-for="node in graph.nodes" :key="node.id" class="node">
          <div class="node-header">
            <el-tag :type="node.type === 'tool' ? 'primary' : 'success'">
              {{ node.type }}
            </el-tag>
            <strong>{{ node.name }}</strong>
          </div>
          <div class="node-details">
            <p><strong>Inputs:</strong> {{ node.inputs.join(', ') }}</p>
            <p><strong>Outputs:</strong> {{ node.outputs.join(', ') }}</p>
          </div>
        </div>
      </div>
      <div class="edges">
        <h4>Workflow Flow:</h4>
        <ul>
          <li v-for="edge in graph.edges" :key="`${edge.from}-${edge.to}`">
            {{ edge.from }} → {{ edge.to }}
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { PlanGraph } from '@/types';

defineProps<{
  graph: PlanGraph;
}>();
</script>

<style scoped>
.graph-container {
  display: flex;
  gap: 20px;
}

.nodes {
  flex: 2;
  display: grid;
  gap: 10px;
}

.node {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 15px;
  background: #f9f9f9;
}

.node-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.edges {
  flex: 1;
}
</style>