<template>
  <div class="project-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>项目管理</span>
          <el-button type="primary" @click="handleCreate">
            <el-icon><Plus /></el-icon>
            新建项目
          </el-button>
        </div>
      </template>

      <el-empty description="暂无项目，请点击新建按钮创建项目" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
const handleCreate = () => {
  // TODO: 打开创建项目对话框
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
