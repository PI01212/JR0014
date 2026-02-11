<template>
	<view class="profile-container">
		<view class="profile-header">
			<image src="/static/logo.png" class="header-logo"></image>
			<text class="header-title">个人中心</text>
		</view>
		
		<view class="user-section">
			<view class="user-card">
				<view class="user-avatar">
					<image :src="userInfo.avatar || '/static/logo.png'" class="avatar-image"></image>
					<view class="avatar-edit" @click="uploadAvatar">
						<text>更换</text>
					</view>
				</view>
				
				<view class="user-info">
					<text class="user-name">{{ userInfo.nickname || userInfo.username || '未登录' }}</text>
					<text class="user-detail">{{ userInfo.age || '' }}岁 | {{ userInfo.gender || '未设置' }}</text>
				</view>
			</view>
		</view>
		
		<view class="menu-section">
			<view class="menu-card">
				<view class="menu-item" @click="navigateToHealthRecord">
					<view class="menu-icon">
						<image src="/static/处方.png" class="menu-icon-img"></image>
					</view>
					<text class="menu-text">健康档案</text>
					<text class="menu-arrow">→</text>
				</view>
				
				<view class="menu-item" @click="navigateToSettings">
					<view class="menu-icon">
						<image src="/static/管理.png" class="menu-icon-img"></image>
					</view>
					<text class="menu-text">设置</text>
					<text class="menu-arrow">→</text>
				</view>
				
				
				<view class="menu-item" @click="logout">
					<view class="menu-icon">
						<image src="/static/时间戳.png" class="menu-icon-img"></image>
					</view>
					<text class="menu-text logout-text">退出登录</text>
					<text class="menu-arrow">→</text>
				</view>
			</view>
		</view>
		
		<view class="version-section">
			<text class="version-text">版本 1.0.0</text>
		</view>
	</view>
</template>

<script>
export default {
	data() {
		return {
			userInfo: {
				username: '',
				nickname: '',
				age: '',
				gender: '',
				avatar: ''
			}
		}
	},
	mounted() {
		this.loadUserInfo()
	},
	methods: {
		// 加载用户信息
		loadUserInfo() {
			const token = uni.getStorageSync('token')
			const user = uni.getStorageSync('user')
			
			// 先从本地存储加载
			if (user) {
				this.userInfo = {
					...this.userInfo,
					username: user.username,
					nickname: user.nickname,
					age: user.age,
					avatar: user.avatar
				}
			}
			
			// 如果有token，从后端获取最新信息
			if (token) {
				uni.request({
					url: 'http://127.0.0.1:8000/api/user/info/',
					method: 'GET',
					header: {
						'Authorization': `Bearer ${token}`
					},
					success: (res) => {
						if (res.statusCode === 200 && res.data) {
							// 处理头像URL，确保是完整路径
							let avatarUrl = this.userInfo.avatar
							if (res.data.avatar) {
								// 检查是否已经是完整URL
								if (res.data.avatar.startsWith('http')) {
									avatarUrl = res.data.avatar
								} else {
									// 转换为完整URL
									avatarUrl = `http://127.0.0.1:8000${res.data.avatar}`
								}
							}
							
							// 更新本地用户信息
							this.userInfo = {
								...this.userInfo,
								username: res.data.user?.username || this.userInfo.username,
								nickname: res.data.nickname || this.userInfo.nickname,
								age: res.data.age || this.userInfo.age,
								avatar: avatarUrl
							}
							
							// 更新本地存储
							const updatedUser = {
								...user,
								username: res.data.user?.username || user?.username,
								nickname: res.data.nickname || user?.nickname,
								age: res.data.age || user?.age,
								avatar: avatarUrl
							}
							uni.setStorageSync('user', updatedUser)
						}
					},
					fail: (err) => {
						console.error('获取用户信息失败:', err)
					}
				})
			}
		},
		
		// 上传头像
		uploadAvatar() {
			uni.chooseImage({
				count: 1,
				sizeType: ['compressed'],
				sourceType: ['album'],
				success: (res) => {
					const tempFilePaths = res.tempFilePaths
					if (tempFilePaths.length > 0) {
						const token = uni.getStorageSync('token')
						if (!token) {
							uni.showToast({
								title: '请先登录',
								icon: 'none'
							})
							return
						}
						
						uni.uploadFile({
							url: 'http://127.0.0.1:8000/api/upload/avatar/',
							filePath: tempFilePaths[0],
							name: 'avatar',
							header: {
								'Authorization': `Bearer ${token}`
							},
							success: (uploadRes) => {
								if (uploadRes.statusCode === 200) {
									const data = JSON.parse(uploadRes.data)
									if (data.avatar_url) {
										// 将相对路径转换为完整URL
										const fullAvatarUrl = `http://127.0.0.1:8000${data.avatar_url}`
										// 更新本地头像路径
										this.userInfo.avatar = fullAvatarUrl
										// 更新本地存储的用户信息
										const user = uni.getStorageSync('user')
										if (user) {
											user.avatar = fullAvatarUrl
											uni.setStorageSync('user', user)
										}
										uni.showToast({
											title: '头像上传成功',
											icon: 'success'
										})
									} else {
										uni.showToast({
											title: '头像上传失败',
											icon: 'none'
										})
									}
								} else {
									uni.showToast({
										title: '头像上传失败',
										icon: 'none'
									})
								}
							},
							fail: (err) => {
								console.error('上传头像失败:', err)
								uni.showToast({
									title: '网络错误',
									icon: 'none'
								})
							}
						})
					}
				}
			})
		},
		
		// 导航到健康档案
		navigateToHealthRecord() {
			uni.navigateTo({
				url: '/pages/profile/health-record'
			})
		},
		
		// 导航到设置
		navigateToSettings() {
			uni.navigateTo({
				url: '/pages/profile/settings'
			})
		},
		
		// 导航到关于
		navigateToAbout() {
			uni.showToast({
				title: '关于功能开发中',
				icon: 'none'
			})
		},
		
		// 退出登录
		logout() {
			uni.showModal({
				title: '退出登录',
				content: '确定要退出登录吗？',
				confirmText: '确定',
				cancelText: '取消',
				success: (res) => {
					if (res.confirm) {
						// 清除本地存储
						uni.removeStorageSync('token')
						uni.removeStorageSync('user')
						
						// 跳转到登录页
						uni.navigateTo({
							url: '/pages/login/login'
						})
					}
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

.profile-container {
	padding: 20rpx;
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}

.profile-header {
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

.user-section {
	margin-bottom: 30rpx;
}

.user-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
	display: flex;
	align-items: center;
}

.user-avatar {
	position: relative;
	margin-right: 20rpx;
}

.avatar-image {
	width: 120rpx;
	height: 120rpx;
	border-radius: 50%;
}

.avatar-edit {
	position: absolute;
	bottom: 0;
	right: 0;
	background-color: var(--theme-color);
	color: #FFFFFF;
	font-size: 18rpx;
	padding: 5rpx 10rpx;
	border-radius: 10rpx;
}

.user-info {
	flex: 1;
}

.user-name {
	font-size: 32rpx;
	font-weight: bold;
	color: var(--text-primary);
	margin-bottom: 10rpx;
}

.user-detail {
	font-size: 24rpx;
	color: var(--text-secondary);
}

.menu-section {
	margin-bottom: 30rpx;
}

.menu-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 10rpx 0;
	box-shadow: var(--card-shadow);
}

.menu-item {
	display: flex;
	align-items: center;
	padding: 25rpx 30rpx;
	border-bottom: 1rpx solid var(--border-color);
}

.menu-item:last-child {
	border-bottom: none;
}

.menu-icon {
	margin-right: 20rpx;
	display: flex;
	align-items: center;
	justify-content: center;
}

.menu-icon-img {
	width: 32rpx;
	height: 32rpx;
}

.menu-text {
	flex: 1;
	font-size: 26rpx;
	color: var(--text-primary);
}

.logout-text {
	color: #FF3B30;
}

.menu-arrow {
	font-size: 24rpx;
	color: var(--text-light);
}

.version-section {
	display: flex;
	justify-content: center;
	align-items: center;
	padding: 30rpx 0;
}

.version-text {
	font-size: 22rpx;
	color: var(--text-light);
}
</style>
