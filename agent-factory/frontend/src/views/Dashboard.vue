<template>
  <div class="dashboard">
    <div class="card">
      <h2>🎛️ Agent Factory Dashboard</h2>
      <p>Create and manage your specialized research agents</p>
      
      <div class="actions">
        <router-link to="/create" class="btn btn-primary">Create New Agent</router-link>
        <router-link to="/templates" class="btn btn-success">Browse Templates</router-link>
      </div>
    </div>

    <div class="projects-section">
      <h3>Your Projects</h3>
      <div v-if="projects.length === 0" class="empty-state">
        <p>No projects yet. Create your first agent to get started!</p>
      </div>
      
      <div v-else class="projects-grid">
        <div v-for="project in projects" :key="project.id" class="project-card card">
          <h4>{{ project.name }}</h4>
          <p>{{ project.spec.requester }}</p>
          <div class="project-meta">
            <span class="tag" :class="getStatusClass(project.status)">{{ project.status }}</span>
            <span class="project-date">{{ formatDate(project.created_at) }}</span>
          </div>
          <div class="project-actions">
            <button v-if="project.status === 'ready'" @click="openChat(project)" class="btn btn-primary">
              💬 Chat with Agent
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Simple Chat Modal -->
    <div v-if="showChat" class="modal-overlay" @click="closeChat">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>🤖 {{ selectedProject?.name }} Agent</h3>
          <button @click="closeChat" class="close-btn">&times;</button>
        </div>
        <div class="chat-container">
          <div class="chat-messages" ref="messagesContainer">
            <div v-for="message in messages" :key="message.id" class="message" :class="message.type">
              <div class="message-content">{{ message.text }}</div>
              <div class="message-time">{{ formatTime(message.timestamp) }}</div>
            </div>
          </div>
          <div class="chat-input">
            <textarea 
              v-model="currentMessage" 
              placeholder="Ask your research question..."
              @keyup.ctrl.enter="sendMessage"
              class="form-textarea"
            ></textarea>
            <button @click="sendMessage" :disabled="!currentMessage.trim() || isTyping" class="btn btn-primary">
              {{ isTyping ? 'Thinking...' : 'Send' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { projectsApi } from '@/services/api';

interface Project {
  id: string;
  name: string;
  spec: { requester: string };
  status: string;
  created_at: string;
}

interface ChatMessage {
  id: string;
  type: 'user' | 'agent';
  text: string;
  timestamp: Date;
}

const projects = ref<Project[]>([]);
const showChat = ref(false);
const selectedProject = ref<Project | null>(null);
const messages = ref<ChatMessage[]>([]);
const currentMessage = ref('');
const isTyping = ref(false);

const loadProjects = async () => {
  try {
    projects.value = await projectsApi.list();
  } catch (error) {
    console.error('Failed to load projects:', error);
  }
};

const getStatusClass = (status: string) => {
  const statusMap: Record<string, string> = {
    created: '',
    generating: 'tag-warning',
    ready: 'tag-success',
    completed: 'tag-success',
    failed: 'tag-warning'
  };
  return statusMap[status] || '';
};

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString();
};

const openChat = (project: Project) => {
  selectedProject.value = project;
  showChat.value = true;
  messages.value = [{
    id: '0',
    type: 'agent',
    text: `Hello! I'm your specialized ${project.name} agent. How can I help with your research today?`,
    timestamp: new Date()
  }];
};

const closeChat = () => {
  showChat.value = false;
  selectedProject.value = null;
  messages.value = [];
  currentMessage.value = '';
};

const sendMessage = async () => {
  if (!currentMessage.value.trim() || !selectedProject.value || isTyping.value) return;

  const userMessage: ChatMessage = {
    id: Date.now().toString(),
    type: 'user',
    text: currentMessage.value,
    timestamp: new Date()
  };

  messages.value.push(userMessage);
  const query = currentMessage.value;
  currentMessage.value = '';
  isTyping.value = true;

  try {
    const result = await projectsApi.chat(selectedProject.value.id, query);
    
    const agentMessage: ChatMessage = {
      id: (Date.now() + 1).toString(),
      type: 'agent',
      text: result.response,
      timestamp: new Date()
    };

    messages.value.push(agentMessage);
  } catch (error) {
    console.error('Chat error:', error);
    const errorMessage: ChatMessage = {
      id: (Date.now() + 1).toString(),
      type: 'agent',
      text: 'Sorry, I encountered an error. Please try again.',
      timestamp: new Date()
    };
    messages.value.push(errorMessage);
  } finally {
    isTyping.value = false;
  }
};

const formatTime = (timestamp: Date) => {
  return timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

onMounted(() => {
  loadProjects();
});
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}

.projects-section {
  margin-top: 2rem;
}

.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
}

.project-card {
  position: relative;
}

.project-card h4 {
  margin-bottom: 0.5rem;
  color: #303133;
}

.project-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 1rem 0;
}

.project-date {
  font-size: 0.8rem;
  color: #666;
}

.project-actions {
  margin-top: 1rem;
}

.empty-state {
  text-align: center;
  padding: 2rem;
  color: #666;
}

/* Modal styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  width: 90%;
  max-width: 600px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  border-bottom: 1px solid #eee;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 500px;
}

.chat-messages {
  flex: 1;
  padding: 1rem;
  overflow-y: auto;
  background: #f9f9f9;
}

.message {
  margin-bottom: 1rem;
  display: flex;
  flex-direction: column;
}

.message.user {
  align-items: flex-end;
}

.message.agent {
  align-items: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 0.75rem;
  border-radius: 12px;
  line-height: 1.4;
}

.user .message-content {
  background: #409eff;
  color: white;
}

.agent .message-content {
  background: white;
  border: 1px solid #ddd;
}

.message-time {
  font-size: 0.7rem;
  color: #666;
  margin-top: 0.25rem;
}

.chat-input {
  padding: 1rem;
  border-top: 1px solid #eee;
  display: flex;
  gap: 1rem;
}

.chat-input textarea {
  flex: 1;
  resize: none;
  height: 60px;
}
</style>