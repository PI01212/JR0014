<template>
	<view class="index-container">
		<!-- 轮播图 -->
		<view class="banner-section">
			<swiper autoplay indicator-dots circular class="banner-swiper">
				<swiper-item v-for="(image, index) in bannerImages" :key="index">
					<image :src="image" class="banner-image" mode="aspectFill"></image>
				</swiper-item>
			</swiper>
		</view>
		
		<!-- 今日血糖 -->
		<view class="blood-sugar-section">
			<view class="section-header">
				<view class="header-left">
					<image src="/static/数据监管.png" class="section-icon"></image>
					<text class="section-title">今日血糖</text>
				</view>
				<text class="section-more" @click="navigateToBloodSugar">查看详情</text>
			</view>
			
			<view class="blood-sugar-card">
				<view class="blood-sugar-content" v-if="todayBloodSugar">
					<view class="blood-sugar-item">
						<text class="blood-sugar-label">空腹</text>
						<text class="blood-sugar-value">{{ todayBloodSugar.fasting || '--' }}</text>
						<text class="blood-sugar-unit">mmol/L</text>
					</view>
					<view class="blood-sugar-divider"></view>
					<view class="blood-sugar-item">
						<text class="blood-sugar-label">餐后</text>
						<text class="blood-sugar-value">{{ todayBloodSugar.postprandial || '--' }}</text>
						<text class="blood-sugar-unit">mmol/L</text>
					</view>
				</view>
				<view class="blood-sugar-empty" v-else>
					<text>今日暂无血糖记录</text>
					<text class="blood-sugar-empty-hint">点击查看详情添加记录</text>
				</view>
			</view>
		</view>
		
		<!-- 备忘录 -->
		<view class="memo-section">
			<view class="section-header">
				<view class="header-left">
					<image src="/static/时间戳.png" class="section-icon"></image>
					<text class="section-title">近期任务</text>
				</view>
				<text class="add-btn" @click="navigateToAddTask">+ 添加</text>
			</view>
			
			<view class="memo-card">
				<view class="memo-content" v-if="todayTasks.length > 0">
					<view class="memo-item" v-for="(task, index) in todayTasks" :key="index">
						<text class="memo-title">{{ task.title }}</text>
						<text class="memo-time">{{ task.task_date }}</text>
					</view>
				</view>
				<view class="memo-empty" v-else>
					<text>今天的任务已经完成啦！</text>
				</view>
			</view>
		</view>
		

	</view>
</template>

<script>
export default {
	data() {
			const today = new Date()
			const minDate = today.toISOString().split('T')[0]
			const maxDate = new Date(today.getFullYear() + 1, today.getMonth(), today.getDate()).toISOString().split('T')[0]
			

			
			return {
				bannerImages: [
					'/static/banner/banner1.png',
					'/static/banner/banner2.png',
					'/static/banner/banner3.png'
				],
				todayBloodSugar: null,
				todayTasks: [],
				minDate: minDate,
				maxDate: maxDate
			}
		},
	mounted() {
			this.loadTodayBloodSugar()
			this.loadTodayTasks()
		},
		onShow() {
			// 每次页面显示时重新加载数据，避免缓存问题
			this.loadTodayBloodSugar()
			this.loadTodayTasks()
		},
	methods: {
		// 加载今日血糖数据
		loadTodayBloodSugar() {
			const token = uni.getStorageSync('token')
			if (!token) {
				// 没有token时清空血糖数据
				this.todayBloodSugar = null
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/blood-sugar/',
				method: 'GET',
				header: {
					'Authorization': `Bearer ${token}`
				},
				success: (response) => {
					if (response.statusCode === 200 && response.data && response.data.records) {
						const records = response.data.records
						// 筛选今日记录
						const today = new Date().toISOString().split('T')[0]
						const todayRecords = records.filter(record => {
							return new Date(record.record_time).toISOString().split('T')[0] === today
						})
						
						if (todayRecords.length > 0) {
							this.todayBloodSugar = {
								fasting: todayRecords[0].blood_sugar,
								postprandial: todayRecords[1]?.blood_sugar
							}
						} else {
							// 今日无记录时清空血糖数据
							this.todayBloodSugar = null
						}
					} else {
						// 响应数据异常时清空血糖数据
						this.todayBloodSugar = null
					}
				},
				fail: (err) => {
					// 请求失败时清空血糖数据
					console.error('加载血糖数据失败:', err)
					this.todayBloodSugar = null
				}
			})
		},
		
		// 加载今日任务
		loadTodayTasks() {
			const token = uni.getStorageSync('token')
			if (!token) {
				// 没有token时清空任务列表
				this.todayTasks = []
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/tasks/',
				method: 'GET',
				header: {
					'Authorization': `Bearer ${token}`
				},
				success: (response) => {
					if (response.statusCode === 200 && response.data && response.data.tasks) {
						const tasks = response.data.tasks
						// 筛选今日任务
						const today = new Date().toISOString().split('T')[0]
						this.todayTasks = tasks.filter(task => task.task_date === today)
					} else {
						// 响应数据异常时清空任务列表
						this.todayTasks = []
					}
				},
				fail: (err) => {
					// 请求失败时清空任务列表
					console.error('加载任务失败:', err)
					this.todayTasks = []
				}
			})
		},
		
		// 跳转到添加任务页面
		navigateToAddTask() {
			uni.navigateTo({
				url: '/pages/task/add-task'
			})
		},
		
		// 跳转到血糖管理页面
		navigateToBloodSugar() {
			uni.switchTab({
				url: '/pages/blood-sugar/blood-sugar'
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

.index-container {
	padding: 20rpx;
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}

/* 轮播图 */
.banner-section {
	width: 100%;
	height: 300rpx;
	margin-bottom: 30rpx;
	border-radius: 15rpx;
	overflow: hidden;
}

.banner-swiper {
	width: 100%;
	height: 100%;
}

.banner-image {
	width: 100%;
	height: 100%;
}

/* 通用样式 */
.section-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 15rpx;
}

.header-left {
	display: flex;
	align-items: center;
}

.section-icon {
	width: 32rpx;
	height: 32rpx;
	margin-right: 10rpx;
}

.section-title {
	font-size: 28rpx;
	font-weight: bold;
	color: var(--text-primary);
}

.section-more {
	font-size: 24rpx;
	color: var(--theme-color);
}

/* 今日血糖 */
.blood-sugar-section {
	margin-bottom: 30rpx;
}

.blood-sugar-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
}

.blood-sugar-content {
	display: flex;
	justify-content: space-around;
	align-items: center;
}

.blood-sugar-item {
	display: flex;
	flex-direction: column;
	align-items: center;
}

.blood-sugar-label {
	font-size: 24rpx;
	color: var(--text-secondary);
	margin-bottom: 10rpx;
}

.blood-sugar-value {
	font-size: 48rpx;
	font-weight: bold;
	color: var(--theme-color);
}

.blood-sugar-unit {
	font-size: 20rpx;
	color: var(--text-light);
	margin-top: 5rpx;
}

.blood-sugar-divider {
	width: 1rpx;
	height: 80rpx;
	background-color: var(--border-color);
}

.blood-sugar-empty {
	display: flex;
	flex-direction: column;
	align-items: center;
	padding: 40rpx 0;
	color: var(--text-light);
}

.blood-sugar-empty-hint {
	font-size: 22rpx;
	margin-top: 10rpx;
	color: var(--text-light);
}

/* 备忘录 */
.memo-section {
	margin-bottom: 30rpx;
}

.memo-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
}

.memo-item {
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 20rpx 0;
	border-bottom: 1rpx solid var(--border-color);
}

.memo-item:last-child {
	border-bottom: none;
}

.memo-title {
	font-size: 26rpx;
	color: var(--text-primary);
	flex: 1;
}

.memo-time {
	font-size: 22rpx;
	color: var(--text-light);
	margin-left: 20rpx;
}

.memo-empty {
	display: flex;
	justify-content: center;
	align-items: center;
	padding: 60rpx 0;
	color: var(--text-light);
	font-size: 24rpx;
}

.add-btn {
	font-size: 24rpx;
	color: var(--theme-color);
	font-weight: 500;
}


</style>
