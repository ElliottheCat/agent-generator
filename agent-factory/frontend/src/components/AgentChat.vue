<template>
  <div class="agent-chat">
    <div class="chat-header">
      <h3>🤖 {{ agentName }}</h3>
      <el-tag type="success">Connected to Bedrock KB</el-tag>
    </div>

    <div class="chat-messages" ref="messagesContainer">
      <div v-for="message in messages" :key="message.id" class="message" :class="message.type">
        <div class="message-content">
          <div class="message-text">{{ message.text }}</div>
          <div v-if="message.citations" class="citations">
            <strong>Sources:</strong>
            <el-tag v-for="citation in message.citations" :key="citation" size="small" class="citation-tag">
              {{ citation }}
            </el-tag>
          </div>
          <div class="message-time">{{ formatTime(message.timestamp) }}</div>
        </div>
      </div>
      
      <div v-if="isTyping" class="message agent typing">
        <div class="message-content">
          <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
      </div>
    </div>

    <div class="chat-input">
      <el-input
        v-model="currentMessage"
        type="textarea"
        :rows="3"
        placeholder="Ask your research question..."
        @keyup.ctrl.enter="sendMessage"
        :disabled="isTyping"
      />
      <div class="input-actions">
        <el-button type="primary" @click="sendMessage" :loading="isTyping" :disabled="!currentMessage.trim()">
          Send Research Query
        </el-button>
        <el-button @click="clearChat" :disabled="isTyping">Clear</el-button>
      </div>
    </div>

    <div class="chat-info">
      <el-collapse>
        <el-collapse-item title="Agent Capabilities" name="capabilities">
          <ul>
            <li v-for="capability in agentCapabilities" :key="capability">{{ capability }}</li>
          </ul>
        </el-collapse-item>
        <el-collapse-item title="Knowledge Base Sources" name="sources">
          <ul>
            <li v-for="source in kbSources" :key="source">{{ source }}</li>
          </ul>
        </el-collapse-item>
      </el-collapse>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { projectsApi } from '@/services/api';
import type { Project } from '@/types';

interface ChatMessage {
  id: string;
  type: 'user' | 'agent';
  text: string;
  timestamp: Date;
  citations?: string[];
}

const props = defineProps<{
  project: Project;
}>();

const currentMessage = ref('');
const messages = ref<ChatMessage[]>([]);
const isTyping = ref(false);
const messagesContainer = ref<HTMLElement>();

const agentName = computed(() => `${props.project.name} Agent`);

const agentCapabilities = computed(() => {
  const capabilities = [];
  if (props.project.spec.modalities.includes('EHR_tables')) {
    capabilities.push('EHR data analysis and cohort building');
  }
  if (props.project.spec.modalities.includes('literature')) {
    capabilities.push('Medical literature search and summarization');
  }
  if (props.project.spec.modalities.includes('imaging')) {
    capabilities.push('Medical imaging analysis');
  }
  if (props.project.spec.modalities.includes('genomics')) {
    capabilities.push('Genomics data processing and variant analysis');
  }
  if (props.project.spec.compliance.includes('HIPAA')) {
    capabilities.push('HIPAA-compliant PHI de-identification');
  }
  return capabilities;
});

const kbSources = computed(() => {
  const sources = ['Medical ontologies (UMLS, SNOMED, MeSH)'];
  if (props.project.spec.modalities.includes('literature')) {
    sources.push('PubMed abstracts and clinical guidelines');
  }
  if (props.project.spec.modalities.includes('EHR_tables')) {
    sources.push('Clinical data schemas and cohort definitions');
  }
  if (props.project.spec.modalities.includes('imaging')) {
    sources.push('Medical imaging protocols and standards');
  }
  if (props.project.spec.modalities.includes('genomics')) {
    sources.push('Genomics databases (ClinVar, dbSNP)');
  }
  return sources;
});

const sendMessage = async () => {
  if (!currentMessage.value.trim() || isTyping.value) return;

  const userMessage: ChatMessage = {
    id: Date.now().toString(),
    type: 'user',
    text: currentMessage.value,
    timestamp: new Date()
  };

  messages.value.push(userMessage);
  const query = currentMessage.value;
  currentMessage.value = '';
  
  await scrollToBottom();
  
  isTyping.value = true;

  try {
    // Call the specialized chat agent
    const result = await projectsApi.chat(props.project.id, query);
    
    const agentMessage: ChatMessage = {
      id: (Date.now() + 1).toString(),
      type: 'agent',
      text: result.response,
      timestamp: new Date(),
      citations: result.citations || []
    };

    messages.value.push(agentMessage);
    
    if (result.artifacts.length > 0) {
      ElMessage.success(`Generated ${result.artifacts.length} artifacts`);
    }

  } catch (error) {
    console.error('Chat error:', error);
    const errorMessage: ChatMessage = {
      id: (Date.now() + 1).toString(),
      type: 'agent',
      text: 'I apologize, but I encountered an error processing your request. Please try again or rephrase your question.',
      timestamp: new Date()
    };
    messages.value.push(errorMessage);
    ElMessage.error('Failed to get response from agent');
  } finally {
    isTyping.value = false;
    await scrollToBottom();
  }
};

const clearChat = () => {
  messages.value = [];
};

const formatTime = (timestamp: Date) => {
  return timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
};

const scrollToBottom = async () => {
  await nextTick();
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
  }
};

// Welcome message
messages.value.push({
  id: '0',
  type: 'agent',
  text: `Hello! I'm your specialized ${props.project.name} agent. I can help you with ${props.project.spec.tasks.join(', ').toLowerCase()}. What would you like to research today?`,
  timestamp: new Date()
});
</script>

<style scoped>
.agent-chat {
  display: flex;
  flex-direction: column;
  height: 600px;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
}

.chat-header {
  padding: 15px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chat-header h3 {
  margin: 0;
}

.chat-messages {
  flex: 1;
  padding: 15px;
  overflow-y: auto;
  background: #f9f9f9;
}

.message {
  margin-bottom: 15px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.agent {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 18px;
  position: relative;
}

.user .message-content {
  background: #409eff;
  color: white;
}

.agent .message-content {
  background: white;
  border: 1px solid #e4e7ed;
}

.message-text {
  margin-bottom: 8px;
  line-height: 1.4;
}

.citations {
  margin-top: 8px;
  font-size: 12px;
}

.citation-tag {
  margin-right: 4px;
}

.message-time {
  font-size: 11px;
  opacity: 0.7;
  text-align: right;
}

.typing {
  opacity: 0.7;
}

.typing-indicator {
  display: flex;
  gap: 4px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #409eff;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.chat-input {
  padding: 15px;
  border-top: 1px solid #e4e7ed;
  background: white;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  margin-top: 10px;
}

.chat-info {
  border-top: 1px solid #e4e7ed;
  background: #fafafa;
}

.chat-info ul {
  margin: 0;
  padding-left: 20px;
}

.chat-info li {
  margin-bottom: 5px;
}
</style>