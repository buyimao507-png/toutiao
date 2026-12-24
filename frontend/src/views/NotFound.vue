<template>
  <div class="not-found-page">
    <van-empty description="页面不存在" image="error">
      <van-button type="primary" size="small" @click="router.replace('/home')">返回首页</van-button>
    </van-empty>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<style scoped>
.not-found-page { padding-top: 100px; }
</style>

