<template>
  <div class="sidebar">
    <div class="sidebar-header">
      <div class="logo">
        <el-icon :size="24" color="#409EFF"><Guide /></el-icon>
        <span>灵境智游</span>
      </div>
    </div>

    <el-menu
      :default-active="activeMenu"
      router
      class="sidebar-menu"
      background-color="#1d1e1f"
      text-color="#bfcbd9"
      active-text-color="#409EFF"
    >
      <el-menu-item index="/admin/dashboard" @click="navigate('/admin/dashboard')">
        <el-icon><DataAnalysis /></el-icon>
        <span>数据大屏</span>
      </el-menu-item>

      <el-menu-item index="/admin/knowledge" @click="navigate('/admin/knowledge')">
        <el-icon><Document /></el-icon>
        <span>知识库管理</span>
      </el-menu-item>

      <el-menu-item index="/admin/digital-human" @click="navigate('/admin/digital-human')">
        <el-icon><Avatar /></el-icon>
        <span>数字人管理</span>
      </el-menu-item>

      <el-menu-item index="/admin/insights" @click="navigate('/admin/insights')">
        <el-icon><TrendCharts /></el-icon>
        <span>游客洞察</span>
      </el-menu-item>
    </el-menu>

    <div class="sidebar-footer">
      <el-button text style="color: #bfcbd9; width: 100%;" @click="handleLogout">
        <el-icon><SwitchButton /></el-icon>
        <span>退出登录</span>
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox } from 'element-plus'

const router = useRouter()
const route = useRoute()

const activeMenu = computed(() => route.path)

const navigate = (path: string) => {
  router.push(path)
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示')
    localStorage.removeItem('admin_token')
    localStorage.removeItem('admin_user')
    router.push('/admin')
  } catch {
    // 取消退出
  }
}
</script>

<style scoped lang="scss">
.sidebar {
  width: 220px;
  background: #1d1e1f;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-header {
  height: 60px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);

  .logo {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #fff;
    font-size: 16px;
    font-weight: 600;
  }
}

.sidebar-menu {
  flex: 1;
  border-right: none;
}

.sidebar-footer {
  padding: 10px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}
</style>
