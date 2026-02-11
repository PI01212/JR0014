<template>
	<view class="register-container">
		<view class="register-header">
			<image src="/static/logo.png" class="logo"></image>
			<text class="title">注册账号</text>
			<text class="subtitle">创建您的糖尿病管理账号</text>
		</view>
		
		<view class="register-form">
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
					<text class="label">昵称</text>
					<input 
						type="text" 
						v-model="form.nickname" 
						placeholder="请输入昵称" 
						class="input"
						/>
					
				</view>
				
				<view class="form-item">
					<text class="label">年龄</text>
					<input 
						type="number" 
						v-model="form.age" 
						placeholder="请输入年龄" 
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
				
				<view class="form-item">
					<text class="label"> 确认密码</text>
					<view class="password-input">
						<input 
						type="text" 
						:password="!showPassword" 
						v-model="form.confirmPassword" 
						placeholder="请确认密码" 
						class="input"
						/>
						<view class="password-toggle" @click="togglePassword">
							<text>{{ showPassword ? '隐藏' : '显示' }}</text>
						</view>
					</view>
				</view>
				
				<button type="primary" class="register-btn" @click="register">注册</button>
			</view>
			
			<view class="login-link">
				<text>已有账号？</text>
				<text class="link" @click="navigateToLogin">立即登录</text>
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
				nickname: '',
				age: '',
				password: '',
				confirmPassword: ''
			},
			showPassword: false
		}
	},
	methods: {
		togglePassword() {
			this.showPassword = !this.showPassword
		},
		register() {
			// 表单验证
			if (!this.form.username || !this.form.nickname || !this.form.age || !this.form.password || !this.form.confirmPassword) {
				uni.showToast({
					title: '请填写完整信息',
					icon: 'none'
				})
				return
			}
			
			if (this.form.password !== this.form.confirmPassword) {
				uni.showToast({
					title: '两次输入的密码不一致',
					icon: 'none'
				})
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/register/',
				method: 'POST',
				header: {
					'Content-Type': 'application/json'
				},
				data: {
					username: this.form.username,
					nickname: this.form.nickname,
					age: parseInt(this.form.age),
					password: this.form.password
				},
				success: (response) => {
					if (response.statusCode === 201) {
						uni.showToast({
							title: '注册成功',
							icon: 'success'
						})
						
						// 跳转到登录页
						setTimeout(() => {
							uni.navigateTo({
								url: '/pages/login/login'
							})
						}, 1500)
					} else {
						uni.showToast({
							title: response.data.error || '注册失败',
							icon: 'none'
						})
					}
				}
			})
		},
		navigateToLogin() {
			uni.navigateTo({
				url: '/pages/login/login'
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

.register-container {
	flex: 1;
	padding: 40rpx;
	background-color: var(--background-light);
	height: 100vh;
	display: flex;
	flex-direction: column;
}

.register-header {
	align-items: center;
	margin-bottom: 40rpx;
	margin-top: 60rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
}

.logo {
	width: 140rpx;
	height: 140rpx;
	margin-bottom: 20rpx;
}

.title {
	font-size: 32rpx;
	font-weight: bold;
	color: var(--text-primary);
	margin-bottom: 10rpx;
}

.subtitle {
	font-size: 22rpx;
	color: var(--text-secondary);
}

.register-form {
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
	margin-bottom: 25rpx;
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
			font-size: 22rpx;
			cursor: pointer;
			z-index: 1;
			pointer-events: auto;
			padding: 10rpx;
		}

.register-btn {
	width: 100%;
	height: 75rpx;
	font-size: 26rpx;
	margin-top: 40rpx;
	border-radius: 10rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border: none;
}

.login-link {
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
