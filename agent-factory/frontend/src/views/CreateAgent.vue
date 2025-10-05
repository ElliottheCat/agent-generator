<template>
  <div class="create-agent">
    <AgentSpecForm @project-created="onProjectCreated" />
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router';
import AgentSpecForm from '@/components/AgentSpecForm.vue';

const router = useRouter();

const onProjectCreated = (project: any) => {
  // Navigate to dashboard after creating project
  router.push('/');
};
</script>

<style scoped>
.create-agent {
  height: 100%;
}
</style>