<template>
  <div class="profile-page">
    <van-nav-bar title="个人信息" left-arrow @click-left="router.back()" fixed />

    <div class="profile-container">
      <van-cell-group inset class="avatar-group">
        <van-cell title="头像" center>
          <template #right-icon>
            <van-image round width="60" height="60" :src="userInfo?.avatar || defaultAvatar" />
          </template>
        </van-cell>
      </van-cell-group>

      <van-cell-group inset class="info-group">
        <van-cell title="用户名" :value="userInfo?.username || '-'" />
        <van-cell title="账号ID" :value="userInfo?.id != null ? `ID: ${userInfo.id}` : '-'" />
        <van-cell title="昵称" :value="userInfo?.nickname || '未设置'" is-link @click="showNicknameDialog" />
        <van-cell title="性别" :value="genderText" is-link @click="showGenderDialog" />
        <van-cell title="个人简介" :value="userBio" is-link @click="showBioDialog" />
      </van-cell-group>

      <van-cell-group inset class="security-group">
        <van-cell title="修改密码" is-link @click="showPasswordConfirm" />
      </van-cell-group>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, h, onMounted } from 'vue'
import { showDialog, showToast, showFailToast } from 'vant'
import { useUserStore } from '../store/user'
import { useRouter } from 'vue-router'

const router = useRouter()
const userStore = useUserStore()
const defaultAvatar = 'https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg'

const userInfo = computed(() => userStore.userInfo)
const userBio = computed(() => userStore.userInfo?.bio || '暂无简介')
const genderText = computed(() => {
  const map = { male: '男', female: '女', unknown: '保密' }
  return map[userStore.userInfo?.gender] || '保密'
})

onMounted(async () => {
  if (!userStore.getLoginStatus) {
    router.replace('/login')
    return
  }
  const result = await userStore.getUserInfoDetail()
  if (!result.success) showFailToast(result.message || '获取用户信息失败')
})

async function showBioDialog() {
  const bio = ref(userInfo.value?.bio || '')
  try {
    await showDialog({
      title: '个人简介',
      showCancelButton: true,
      message: h('textarea', {
        value: bio.value,
        maxlength: 500,
        onInput: e => { bio.value = e.target.value },
        style: 'width:100%;height:90px;border:1px solid #dcdee0;border-radius:4px;padding:8px;box-sizing:border-box;'
      })
    })
    const result = await userStore.updateUserBio(bio.value.trim())
    showToast(result.message)
  } catch {
    // 取消
  }
}

async function showNicknameDialog() {
  const nickname = ref(userInfo.value?.nickname || '')
  try {
    const action = await showDialog({
      title: '昵称',
      showCancelButton: true,
      message: h('input', {
        type: 'text',
        value: nickname.value,
        maxlength: 50,
        onInput: e => { nickname.value = e.target.value },
        style: 'width:100%;border:1px solid #dcdee0;border-radius:4px;padding:8px;box-sizing:border-box;'
      })
    })
    if (action !== 'confirm') return
    const result = await userStore.updateUserProfile({ nickname: nickname.value.trim() })
    showToast(result.message)
  } catch {
    // 取消
  }
}

async function showGenderDialog() {
  try {
    const action = await showDialog({
      title: '性别',
      showCancelButton: true,
      message: '请选择性别',
      confirmButtonText: '男',
      cancelButtonText: '女',
    })
    const gender = action === 'confirm' ? 'male' : 'female'
    const result = await userStore.updateUserProfile({ gender })
    showToast(result.message)
  } catch {
    // 取消
  }
}

async function showPasswordConfirm() {
  const oldPassword = ref('')
  const newPassword = ref('')
  const confirmPassword = ref('')
  try {
    const action = await showDialog({
      title: '修改密码',
      showCancelButton: true,
      message: h('div', { style: 'text-align:left;padding:10px 0' }, [
        h('div', { style: 'margin-bottom:10px' }, [
          h('div', { style: 'margin-bottom:5px' }, '当前密码：'),
          h('input', { type: 'password', onInput: e => { oldPassword.value = e.target.value }, style: 'width:100%;border:1px solid #dcdee0;border-radius:4px;padding:8px;box-sizing:border-box' })
        ]),
        h('div', { style: 'margin-bottom:10px' }, [
          h('div', { style: 'margin-bottom:5px' }, '新密码（至少6位）：'),
          h('input', { type: 'password', onInput: e => { newPassword.value = e.target.value }, style: 'width:100%;border:1px solid #dcdee0;border-radius:4px;padding:8px;box-sizing:border-box' })
        ]),
        h('div', [
          h('div', { style: 'margin-bottom:5px' }, '确认新密码：'),
          h('input', { type: 'password', onInput: e => { confirmPassword.value = e.target.value }, style: 'width:100%;border:1px solid #dcdee0;border-radius:4px;padding:8px;box-sizing:border-box' })
        ])
      ])
    })
    if (action !== 'confirm') return
    if (newPassword.value !== confirmPassword.value) {
      showToast('两次输入的新密码不一致')
      return
    }
    const result = await userStore.updatePassword(oldPassword.value, newPassword.value)
    showToast(result.message)
  } catch {
    // 取消
  }
}
</script>

<style scoped>
.profile-page { padding-top: 46px; padding-bottom: 30px; background-color: var(--background-color, #f7f8fa); min-height: 100vh; }
.profile-container { padding-top: 16px; }
</style>

