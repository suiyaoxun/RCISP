<template>
  <div class="bg">
    <!-- 自定义登录表单 -->
    <div class="login-container">
      <div class="login-box">
        <img :src="logo" alt="Logo" class="logo" />
        <h2 class="title">{{ title }}</h2>
        <el-form ref="loginForm" :model="form" label-position="left" label-width="60px">
          <el-form-item label="账号">
            <el-input v-model="form.account" placeholder="请输入用户名" />
          </el-form-item>
          <el-form-item label="密码">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              @keyup.enter.native="handleLogin"
            />
          </el-form-item>
          <el-form-item>
            <el-button
              type="primary"
              style="width: 100%"
              :loading="loading"
              @click="handleLogin"
            >
              登录
            </el-button>
          </el-form-item>
          <div class="extra-links">
            <el-link type="primary" @click="showRegisterTip">注册</el-link>
            <el-link type="primary" @click="loginHelp">登录帮助</el-link>
          </div>
        </el-form>
      </div>
    </div>

    <!-- 背景柔和光斑 -->
    <div class="bg-effect"></div>
  </div>
</template>

<script>
import axios from '$ui/utils/axios'
import dataServerIp from '../assets/js/dataserverip'

// 设置正确的后端地址
axios.defaults.baseURL = dataServerIp.dataServerIp

export default {
  props: {
    urlQueryName: {
      type: String,
      default: 'url'
    },
    defaultUrl: {
      type: String,
      default: '/layout'
    }
  },
  data() {
    return {
      title: '红色文化智能知识服务平台',
      logo: require('../assets/logo03.png'),
      loading: false,
      form: {
        account: '',
        password: ''
      }
    }
  },
  methods: {
    async handleLogin() {
      const { account, password } = this.form;
      if (!account || !password) {
        this.$message.warning('请输入用户名和密码');
        return;
      }

      this.loading = true;
      try {
        // 发送 POST 请求
        const response = await axios.post('/login', {
          username: account,
          password: password
        }, {
          headers: {
            'Content-Type': 'application/json'
          },
          withCredentials: false
        });

        if (response.data.code === 200) {
          this.$message.success('登录成功');
          // 模拟原 my-login 的 success 回调
          const res = { id: account, token: password };
          this.handleSuccess(res);
        } else {
          this.$message.error(response.data.msg || '登录失败');
        }
      } catch (error) {
        console.error('登录请求异常:', error);
        this.$message.error('网络错误，请检查后端是否运行');
      } finally {
        this.loading = false;
      }
    },

    handleSuccess(res) {
      console.log('登录成功:', res);
      if (this.$access) {
        this.$access.login(res);
      }
      window.localStorage.setItem('username', res.id);
      this.redirect();
    },

    redirect() {
      const redirectUrl = this.$route.query[this.urlQueryName] || this.defaultUrl;
      const path = decodeURIComponent(redirectUrl);
      const { fullPath, path: currentPath } = this.$route;
      if (path === fullPath || path === currentPath || path === window.location.href) return;

      if (/^https?:\/\//.test(path)) {
        window.location.href = path;
      } else {
        this.$router.push(path);
      }
    },

    showRegisterTip() {
      this.$alert(
        '请先尝试登录，若提示“用户不存在”，再点击注册。',
        '注册说明',
        { confirmButtonText: '确定', type: 'info' }
      );
    },

    loginHelp() {
      this.$alert(
        '先输入用户名和密码，点击登录，若提示用户不存在，再点击注册，注册成功会有消息提示。',
        '登录帮助',
        { confirmButtonText: '确定', type: 'info' }
      );
    }
  },

  created() {
    if (this.$access && this.$access.isLogin()) {
      this.redirect();
    }
  }
}
</script>

<style lang="scss" scoped>
.bg {
  position: relative;
  width: 100%;
  height: 100%;
  background: url("../assets/kg02.png") center center no-repeat;
  background-size: cover;
}

.login-container {
  position: absolute;
  top: 56%;
  left: 50%;
  transform: translate(-50%, -50%);
  margin-left: -60px;
  z-index: 10;
  width: 100%;
  max-width: 400px;
  padding: 0 20px;
}

.login-box {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 10px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.logo {
  display: block;
  width: 80px;
  height: auto;
  margin: 0 auto 15px;
}

.title {
  text-align: center;
  margin-bottom: 20px;
  font-size: 20px;
  color: #333;
}

.extra-links {
  display: flex;
  justify-content: space-between;
  margin-top: 10px;
}

.bg-effect {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 5;
  background: radial-gradient(circle at 20% 20%, rgba(255, 255, 255, 0.18), transparent 18%),
              radial-gradient(circle at 80% 35%, rgba(255, 238, 200, 0.14), transparent 20%),
              radial-gradient(circle at 50% 80%, rgba(255, 215, 180, 0.12), transparent 24%);
  opacity: 0.9;
}

.bg::before {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.07), rgba(255, 255, 255, 0) 50%, rgba(255, 240, 220, 0.08));
  z-index: 4;
}
</style>