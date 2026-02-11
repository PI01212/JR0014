<template>
	<view class="login-container">
		<view class="login-header">
			<image src="/static/logo.png" class="logo"></image>
			<text class="title">糖尿病管理</text>
			<text class="subtitle">智能管理，健康生活</text>
		</view>
		
		<view class="login-form">
			<view class="form-card">
				<view class="form-item">
					<text class="label">用户名</text>
					<input 
					type="text" 
					v-model="form.username" 
					placeholder="请输入用户名" 
					class="input"
					/>
				
				</view>
				
				<view class="form-item">
					<text class="label">密码</text>
					<view class="password-input">
						<input 
						type="text" 
						:password="!showPassword" 
						v-model="form.password" 
						placeholder="请输入密码" 
						class="input"
						/>
					
						<view class="password-toggle" @click="togglePassword">
							<text>{{ showPassword ? '隐藏' : '显示' }}</text>
						</view>
					</view>
				</view>
				
				<button type="primary" class="login-btn" @click="login">登录</button>
			</view>
			
			<view class="register-link">
				<text>还没有账号？</text>
				<text class="link" @click="navigateToRegister">立即注册</text>
			</view>
		</view>
	</view>
</template>

<script>
export default {
	data() {
		return {
			form: {
				username: '',
				password: ''
			},
			showPassword: false
		}
	},
	methods: {
		togglePassword() {
			this.showPassword = !this.showPassword
		},
		login() {
			// 表单验证
			if (!this.form.username || !this.form.password) {
				uni.showToast({
					title: '请填写完整信息',
					icon: 'none'
				})
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/login/',
				method: 'POST',
				header: {
					'Content-Type': 'application/json'
				},
				data: this.form,
				success: (response) => {
					if (response.statusCode === 200) {
						const data = response.data
						// 保存token和用户信息
						uni.setStorageSync('token', data.tokens.access)
						uni.setStorageSync('user', data.user)
						
						uni.showToast({
							title: '登录成功',
							icon: 'success'
						})
						
						// 跳转到首页
						uni.switchTab({
							url: '/pages/index/index'
						})
					} else {
						uni.showToast({
							title: response.data.error || '登录失败',
							icon: 'none'
						})
					}
				}
			})
		},
		navigateToRegister() {
			uni.navigateTo({
				url: '/pages/register/register'
			})
		}
	}
}
</script>

<style scoped>
/* 主题色 */
:root {
	--theme-color: #87CEFA;
	--text-primary: #333333;
	--text-secondary: #666666;
	--text-light: #999999;
	--background-light: #F5F5F5;
	--border-color: #E5E5E5;
	--card-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);
}

.login-container {
	flex: 1;
	padding: 40rpx;
	background-color: var(--background-light);
	height: 100vh;
	display: flex;
	flex-direction: column;
}

.login-header {
	align-items: center;
	margin-bottom: 60rpx;
	margin-top: 80rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
}

.logo {
	width: 160rpx;
	height: 160rpx;
	margin-bottom: 30rpx;
}

.title {
	font-size: 36rpx;
	font-weight: bold;
	color: var(--text-primary);
	margin-bottom: 15rpx;
}

.subtitle {
	font-size: 24rpx;
	color: var(--text-secondary);
	margin-bottom: 20rpx;
}

.login-form {
	flex: 1;
	display: flex;
	flex-direction: column;
	align-items: center;
}

.form-card {
	width: 100%;
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 40rpx;
	box-shadow: var(--card-shadow);
	margin-bottom: 30rpx;
}

.form-item {
	margin-bottom: 30rpx;
}

.label {
	display: block;
	font-size: 26rpx;
	font-weight: 500;
	color: var(--text-primary);
	margin-bottom: 10rpx;
}

.input {
			width: 100%;
			height: 75rpx;
			background-color: var(--background-light);
			border-radius: 10rpx;
			font-size: 26rpx;
			border: 1rpx solid var(--border-color);
			padding: 0 20rpx;
			box-sizing: border-box;
			z-index: 0;
		}

.password-input {
	display: flex;
	align-items: center;
	position: relative;
}

.password-toggle {
			position: absolute;
			right: 20rpx;
			color: var(--theme-color);
			font-size: 24rpx;
			cursor: pointer;
			z-index: 1;
			pointer-events: auto;
			padding: 10rpx;
		}

.login-btn {
	width: 100%;
	height: 75rpx;
	font-size: 26rpx;
	margin-top: 40rpx;
	border-radius: 10rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border: none;
}

.register-link {
	margin-top: 30rpx;
	text-align: center;
	font-size: 24rpx;
	color: var(--text-secondary);
}

.link {
	color: var(--theme-color);
	margin-left: 10rpx;
	font-weight: 500;
}
</style>
