<template>
  <div class="settings-container">
    <van-nav-bar :title="$t('settings.title')" left-arrow @click-left="router.back()" />

    <div class="settings-list">
      <van-cell-group inset :title="$t('settings.personalization')">
        <van-cell :title="$t('settings.themeCustomization')" is-link @click="showThemePopup = true" />
        <van-cell :title="$t('settings.languageSettings')" is-link @click="showLanguagePopup = true" />
      </van-cell-group>

      <van-cell-group inset :title="$t('settings.account')">
        <van-cell :title="$t('settings.privacySettings')" is-link @click="showDialog({ title: '隐私设置', message: '登录凭证仅保存在本机，退出登录将立即清除并通知服务端作废。' })" />
        <van-cell :title="$t('settings.notificationSettings')" is-link @click="router.push('/notification')" />
        <van-cell :title="$t('settings.aboutUs')" is-link @click="showDialog({ title: '关于我们', message: '头条新闻 v1.1.0，支持新闻浏览、搜索、评论、收藏、历史与 AI 问答。' })" />
      </van-cell-group>
    </div>

    <van-popup v-model:show="showThemePopup" position="bottom" round :style="{ height: '40%' }">
      <div class="popup-title">{{ $t('settings.selectTheme') }}</div>
      <div class="theme-list">
        <div v-for="theme in themeList" :key="theme.id" class="theme-item" :class="{ active: currentTheme === theme.id }" @click="changeTheme(theme.id)">
          <div class="theme-color" :style="{ backgroundColor: theme.primaryColor }"></div>
          <div class="theme-name">{{ theme.name }}</div>
        </div>
      </div>
    </van-popup>

    <van-popup v-model:show="showLanguagePopup" position="bottom" round :style="{ height: '40%' }">
      <div class="popup-title">{{ $t('settings.selectLanguage') }}</div>
      <van-cell-group inset>
        <van-cell
          v-for="lang in languageOptions"
          :key="lang.value"
          :title="lang.label"
          clickable
          @click="changeLanguage(lang.value)"
          :class="{ 'language-active': currentLanguage === lang.value }"
        >
          <template #right-icon>
            <van-icon v-if="currentLanguage === lang.value" name="checked" color="#1989fa" />
          </template>
        </van-cell>
      </van-cell-group>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { showDialog, showToast } from 'vant'
import { useThemeStore } from '../store/theme'
import { useI18n } from 'vue-i18n'
import { useLanguageStore } from '../store/language'

const router = useRouter()
const themeStore = useThemeStore()
const languageStore = useLanguageStore()
const { t, locale } = useI18n()

const showThemePopup = ref(false)
const themeList = computed(() => themeStore.getAllThemes)
const currentTheme = computed(() => themeStore.getCurrentTheme)

const changeTheme = (themeId) => {
  themeStore.setTheme(themeId)
  showToast(t('settings.themeChanged'))
  showThemePopup.value = false
}

const showLanguagePopup = ref(false)
const currentLanguage = computed(() => languageStore.getCurrentLanguage)
const languageOptions = [
  { label: '简体中文', value: 'zh-CN' },
  { label: 'English', value: 'en-US' }
]

const changeLanguage = (value) => {
  languageStore.setLanguage(value)
  locale.value = value
  showLanguagePopup.value = false
  showToast(t('settings.languageChanged'))
}
</script>

<style scoped>
.settings-container { min-height: 100vh; background-color: var(--background-color); color: var(--text-color); padding-top: 46px; padding-bottom: 20px; }
.settings-list { margin-top: 20px; }
.popup-title { text-align: center; padding: 16px; font-size: 16px; font-weight: bold; border-bottom: 1px solid #eee; }
.theme-list { display: flex; flex-wrap: wrap; padding: 16px; }
.theme-item { width: 25%; display: flex; flex-direction: column; align-items: center; margin-bottom: 16px; cursor: pointer; }
.theme-color { width: 40px; height: 40px; border-radius: 50%; margin-bottom: 8px; border: 2px solid transparent; }
.theme-item.active .theme-color { border-color: #1989fa; }
.theme-name { font-size: 12px; }
.language-active { background-color: #f5f5f5; }
</style>

