<template>
  <div id="app">
    <header class="app-header">
      <div class="header-content">
        <div class="logo">
          <h1>🎛️ Agent Factory</h1>
          <p>Auto-creates domain agents for researchers</p>
        </div>
        <nav class="nav">
          <a href="#" class="nav-link">Dashboard</a>
          <a href="#" class="nav-link">Create Agent</a>
          <a href="#" class="nav-link">Templates</a>
        </nav>
      </div>
    </header>

    <main class="app-main">
      <div class="dashboard">
        <div class="card">
          <h2>🎛️ Agent Factory</h2>
          <p>Your specialized research agents are ready!</p>
          <button class="btn btn-primary">Start Backend Server</button>
        </div>
      </div>
    </main>

    <footer class="app-footer">
      <p>&copy; 2024 Agent Factory - Powered by Strands SDK & AWS Bedrock</p>
    </footer>
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1rem 2rem;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
}

.logo h1 {
  font-size: 1.5rem;
  margin-bottom: 0.25rem;
}

.logo p {
  font-size: 0.9rem;
  opacity: 0.9;
}

.nav {
  display: flex;
  gap: 2rem;
}

.nav-link {
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.nav-link:hover,
.nav-link.router-link-active {
  background-color: rgba(255, 255, 255, 0.2);
}

.app-main {
  flex: 1;
  background: #f5f7fa;
  padding: 2rem;
}

.app-footer {
  background: #303133;
  color: white;
  text-align: center;
  padding: 1rem;
}

/* Utility classes */
.btn {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s;
}

.btn-primary {
  background: #409eff;
  color: white;
}

.btn-primary:hover {
  background: #337ecc;
}

.btn-success {
  background: #67c23a;
  color: white;
}

.btn-success:hover {
  background: #529b2e;
}

.card {
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 1rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-input {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 0.9rem;
}

.form-textarea {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 0.9rem;
  resize: vertical;
  min-height: 100px;
}

.tag {
  display: inline-block;
  padding: 0.25rem 0.5rem;
  background: #f0f9ff;
  color: #1e40af;
  border-radius: 4px;
  font-size: 0.8rem;
  margin: 0.25rem;
}

.tag-success {
  background: #f0fdf4;
  color: #166534;
}

.tag-warning {
  background: #fffbeb;
  color: #92400e;
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 1rem;
  }
  
  .nav {
    gap: 1rem;
  }
  
  .app-main {
    padding: 1rem;
  }
}
</style>