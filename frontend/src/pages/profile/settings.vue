<template>
	<view class="settings-container">
		<view class="settings-header">
			<image src="/static/logo.png" class="header-logo"></image>
			<text class="header-title">设置</text>
		</view>
		
		<view class="settings-section">
			<view class="settings-card">
				<view class="settings-item" @click="showUpdateNicknamePopup = true">
					<text class="settings-text">更新昵称</text>
					<text class="settings-arrow">→</text>
				</view>
				
				<view class="settings-item" @click="showUpdatePasswordPopup = true">
					<text class="settings-text">更新密码</text>
					<text class="settings-arrow">→</text>
				</view>
			</view>
		</view>
		
		<!-- 更新昵称弹窗 -->
		<view v-if="showUpdateNicknamePopup" class="popup-container">
			<view class="popup-backdrop" @click="showUpdateNicknamePopup = false"></view>
			<view class="popup-content">
				<view class="popup-header">
					<text class="popup-title">更新昵称</text>
					<text class="popup-close" @click="showUpdateNicknamePopup = false">取消</text>
				</view>
				
				<view class="popup-body">
					<view class="form-item">
						<text class="label">新昵称</text>
						<input 
							type="text" 
							v-model="updateNicknameForm.nickname" 
							placeholder="请输入新昵称"
							class="input"
						>
							</input>
					</view>
				</view>
				
				<view class="popup-footer">
					<button type="primary" class="confirm-btn" @click="updateNickname">确定</button>
				</view>
			</view>
		</view>
		
		<!-- 更新密码弹窗 -->
		<view v-if="showUpdatePasswordPopup" class="popup-container">
			<view class="popup-backdrop" @click="showUpdatePasswordPopup = false"></view>
			<view class="popup-content">
				<view class="popup-header">
					<text class="popup-title">更新密码</text>
					<text class="popup-close" @click="showUpdatePasswordPopup = false">取消</text>
				</view>
				
				<view class="popup-body">
					<view class="form-item">
						<text class="label">旧密码</text>
						<input 
							type="password" 
							v-model="updatePasswordForm.old_password" 
							placeholder="请输入旧密码"
							class="input"
						>
							</input>
					</view>
					
					<view class="form-item">
						<text class="label">新密码</text>
						<input 
							type="password" 
							v-model="updatePasswordForm.new_password" 
							placeholder="请输入新密码"
							class="input"
						>
							</input>
					</view>
					
					<view class="form-item">
						<text class="label">确认新密码</text>
						<input 
							type="password" 
							v-model="updatePasswordForm.confirm_password" 
							placeholder="请再次输入新密码"
							class="input"
						>
							</input>
					</view>
				</view>
				
				<view class="popup-footer">
					<button type="primary" class="confirm-btn" @click="updatePassword">确定</button>
				</view>
			</view>
		</view>
	</view>
</template>

<script>
export default {
	data() {
		return {
			showUpdateNicknamePopup: false,
			showUpdatePasswordPopup: false,
			updateNicknameForm: {
				nickname: ''
			},
			updatePasswordForm: {
				old_password: '',
				new_password: '',
				confirm_password: ''
			}
		}
	},
	methods: {
		// 更新昵称
		updateNickname() {
			if (!this.updateNicknameForm.nickname) {
				uni.showToast({
					title: '请输入新昵称',
					icon: 'none'
				})
				return
			}
			
			const token = uni.getStorageSync('token')
			if (!token) {
				uni.showToast({
					title: '请先登录',
					icon: 'none'
				})
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/user/info/',
				method: 'PUT',
				header: {
					'Content-Type': 'application/json',
					'Authorization': `Bearer ${token}`
				},
				data: {
					nickname: this.updateNicknameForm.nickname
				},
				success: (res) => {
					if (res.statusCode === 200) {
						uni.showToast({
							title: '昵称更新成功',
							icon: 'success'
						})
						// 更新本地存储的用户信息
						const user = uni.getStorageSync('user')
						if (user) {
							user.nickname = this.updateNicknameForm.nickname
							uni.setStorageSync('user', user)
						}
						// 关闭弹窗
						this.showUpdateNicknamePopup = false
						// 清空表单
						this.updateNicknameForm.nickname = ''
					} else {
						uni.showToast({
							title: '昵称更新失败',
							icon: 'none'
						})
					}
				},
				fail: (err) => {
					console.error('更新昵称失败:', err)
					uni.showToast({
						title: '网络错误',
						icon: 'none'
					})
				}
			})
		},
		
		// 更新密码
		updatePassword() {
			if (!this.updatePasswordForm.old_password || !this.updatePasswordForm.new_password) {
				uni.showToast({
					title: '旧密码和新密码不能为空',
					icon: 'none'
				})
				return
			}
			
			if (this.updatePasswordForm.new_password !== this.updatePasswordForm.confirm_password) {
				uni.showToast({
					title: '两次输入的新密码不一致',
					icon: 'none'
				})
				return
			}
			
			const token = uni.getStorageSync('token')
			if (!token) {
				uni.showToast({
					title: '请先登录',
					icon: 'none'
				})
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/user/password/',
				method: 'POST',
				header: {
					'Content-Type': 'application/json',
					'Authorization': `Bearer ${token}`
				},
				data: {
					old_password: this.updatePasswordForm.old_password,
					new_password: this.updatePasswordForm.new_password,
					confirm_password: this.updatePasswordForm.confirm_password
				},
				success: (res) => {
					if (res.statusCode === 200) {
						uni.showToast({
							title: '密码更新成功',
							icon: 'success'
						})
						// 关闭弹窗
						this.showUpdatePasswordPopup = false
						// 清空表单
						this.updatePasswordForm.old_password = ''
						this.updatePasswordForm.new_password = ''
						this.updatePasswordForm.confirm_password = ''
					} else {
						const data = res.data
						uni.showToast({
							title: data.error || '密码更新失败',
							icon: 'none'
						})
					}
				},
				fail: (err) => {
					console.error('更新密码失败:', err)
					uni.showToast({
						title: '网络错误',
						icon: 'none'
					})
				}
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

.settings-container {
	padding: 20rpx;
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}

.settings-header {
	display: flex;
	align-items: center;
	margin-bottom: 30rpx;
}

.header-logo {
	width: 50rpx;
	height: 50rpx;
	margin-right: 15rpx;
}

.header-title {
	font-size: 32rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.settings-section {
	padding: 0 20rpx;
}

.settings-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 10rpx 0;
	box-shadow: var(--card-shadow);
}

.settings-item {
	display: flex;
	align-items: center;
	padding: 25rpx 30rpx;
	border-bottom: 1rpx solid var(--border-color);
}

.settings-item:last-child {
	border-bottom: none;
}

.settings-text {
	flex: 1;
	font-size: 26rpx;
	color: var(--text-primary);
}

.settings-arrow {
	font-size: 24rpx;
	color: var(--text-light);
}

/* 弹窗样式 */
.popup-container {
	position: fixed;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	z-index: 9999;
	display: flex;
	justify-content: center;
	align-items: flex-end;
}

.popup-backdrop {
	position: absolute;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	background-color: rgba(0, 0, 0, 0.5);
}

.popup-content {
	position: relative;
	background-color: #FFFFFF;
	border-radius: 20rpx 20rpx 0 0;
	width: 100%;
	max-height: 80vh;
	padding: 30rpx;
	box-sizing: border-box;
}

.popup-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 30rpx;
	padding-bottom: 20rpx;
	border-bottom: 1rpx solid var(--border-color);
}

.popup-title {
	font-size: 28rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.popup-close {
	font-size: 24rpx;
	color: var(--text-secondary);
	padding: 10rpx;
}

.popup-body {
	margin-bottom: 30rpx;
}

.form-item {
	margin-bottom: 25rpx;
}

.label {
	font-size: 24rpx;
	color: var(--text-primary);
	margin-bottom: 10rpx;
	display: block;
}

.input {
	width: 100%;
	height: 75rpx;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 0 20rpx;
	font-size: 26rpx;
	border: 1rpx solid var(--border-color);
	box-sizing: border-box;
}

.popup-footer {
	margin-top: 20rpx;
}

.confirm-btn {
	width: 100%;
	height: 75rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border-radius: 10rpx;
	font-size: 26rpx;
	font-weight: 500;
}
</style>