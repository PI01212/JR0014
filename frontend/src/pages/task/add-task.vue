<template>
	<view class="add-task-container">
		<view class="add-task-content">
			<view class="form-card">
				<view class="form-item">
					<text class="form-label">日期</text>
					<view class="date-picker-wrapper">
						<picker 
							mode="date" 
							:value="taskForm.task_date" 
							start="2026-01-01" 
							end="2026-12-31" 
							@change="handleDateChange"
						>
							<view class="date-picker-content">
								{{ formattedDate }}
							</view>
						</picker>
					</view>
				</view>
				
				<view class="form-item">
					<text class="form-label">标题</text>
					<input 
						type="text" 
						v-model="taskForm.title" 
						placeholder="请输入任务标题" 
						class="form-input"
					>
					</input>
				</view>
				
				<view class="form-buttons">
					<button type="default" class="cancel-btn" @click="navigateBack">取消</button>
					<button type="primary" class="save-btn" @click="addTask">保存</button>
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
		
		return {
			taskForm: {
				title: '',
				task_date: minDate
			}
		}
	},
	computed: {
		formattedDate() {
			if (!this.taskForm.task_date) return '';
			const date = new Date(this.taskForm.task_date);
			const year = date.getFullYear();
			const month = String(date.getMonth() + 1).padStart(2, '0');
			const day = String(date.getDate()).padStart(2, '0');
			return `${year}年${month}月${day}日`;
		}
	},
	methods: {
		// 添加任务
		addTask() {
			if (!this.taskForm.title) {
				uni.showToast({
					title: '请输入任务标题',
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
				url: 'http://127.0.0.1:8000/api/tasks/',
				method: 'POST',
				header: {
					'Content-Type': 'application/json',
					'Authorization': `Bearer ${token}`
				},
				data: {
					title: this.taskForm.title,
					task_date: this.taskForm.task_date
				},
				success: (response) => {
					if (response.statusCode === 201) {
						uni.showToast({
							title: '任务添加成功',
							icon: 'success'
						})
						
						// 跳回首页
						setTimeout(() => {
							this.navigateBack()
						}, 1500)
					} else {
						uni.showToast({
							title: '任务添加失败',
							icon: 'none'
						})
					}
				}
			})
		},
		
		// 跳回首页
		navigateBack() {
			uni.navigateBack({
				delta: 1
			})
		},
		
		// 处理日期选择变化
		handleDateChange(e) {
			this.taskForm.task_date = e.detail.value;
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

.add-task-container {
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}



/* 页面内容 */
.add-task-content {
	padding: 30rpx;
}

.form-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 40rpx;
	box-shadow: var(--card-shadow);
}

.form-item {
	margin-bottom: 30rpx;
}

.form-label {
	display: block;
	font-size: 26rpx;
	font-weight: 500;
	color: var(--text-primary);
	margin-bottom: 15rpx;
}

.date-picker-wrapper {
			width: 100%;
			height: 75rpx;
			background-color: var(--background-light);
			border-radius: 10rpx;
			border: 1rpx solid var(--border-color);
			padding: 0 20rpx;
			display: flex;
			align-items: center;
			box-sizing: border-box;
		}

		.date-picker-content {
			width: 100%;
			height: 100%;
			display: flex;
			align-items: center;
			justify-content: flex-start;
			font-size: 26rpx;
			color: var(--text-primary);
		}

.form-input {
	width: 100%;
	height: 75rpx;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 0 20rpx;
	font-size: 26rpx;
	border: 1rpx solid var(--border-color);
	box-sizing: border-box;
}

.form-buttons {
	display: flex;
	justify-content: space-between;
	margin-top: 50rpx;
}

.cancel-btn {
	flex: 1;
	margin-right: 20rpx;
	height: 75rpx;
	background-color: var(--background-light);
	color: var(--text-secondary);
	border-radius: 10rpx;
	font-size: 26rpx;
	border: 1rpx solid var(--border-color);
}

.save-btn {
	flex: 1;
	margin-left: 20rpx;
	height: 75rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border-radius: 10rpx;
	font-size: 26rpx;
	border: none;
}
</style>