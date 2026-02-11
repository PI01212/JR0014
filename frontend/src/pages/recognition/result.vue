<template>
	<view class="result-container">
		<view class="result-content" v-if="recognitionResult">
			<!-- 图片和基本信息区域 -->
			<view class="basic-info-section">
				<view class="image-area">
					<image :src="getImageUrl(recognitionResult.image_path)" class="food-image"></image>
				</view>
				<view class="info-area">
					<text class="food-name">{{ recognitionResult.food_name }}</text>
					<text class="sugar-content">含糖量(每100g)：{{ recognitionResult.sugar_content }}</text>
				</view>
			</view>
			
			<!-- 评分区域 -->
			<view class="score-section">
				<text class="score-title">推荐评分</text>
				<view class="stars-container">
							<view class="star" v-for="i in stars" :key="i">
								<text class="star-icon" :class="{
									'star-full': actualScore >= i,
									'star-empty': actualScore < i
								}">
									{{ actualScore >= i ? '★' : '☆' }}
								</text>
							</view>
							<!-- 调试信息 -->
						</view>
				<text class="score-text">{{ actualScore }}分</text>
			</view>
			
			<!-- 推荐理由区域 -->
			<view class="reason-section">
				<text class="reason-title">推荐原因</text>
				<view class="reason-card">
					<text class="reason-content">{{ recognitionResult.recommendation_reason }}</text>
				</view>
			</view>
			
			<!-- 日期区域 -->
			<view class="date-section">
				<text class="date-text">{{ formatDate(recognitionResult.created_at) }}</text>
			</view>
		</view>
		
		<uni-loading-icon v-if="loading" text="加载中..."></uni-loading-icon>
		
		<view class="error-section" v-if="error">
			<image src="/static/error.png" class="error-icon"></image>
			<text class="error-text">{{ error }}</text>
			<button type="default" class="retry-btn" @click="loadResult">重新加载</button>
		</view>
	</view>
</template>

<script>
export default {
	data() {
		return {
			recognitionResult: null,
			loading: true,
			error: null,
			recordId: null
		}
	},
	computed: {
		// 计算实际评分，确保是整数
		actualScore() {
			if (!this.recognitionResult || !this.recognitionResult.recommendation_score) {
				return 0
			}
			const rawScore = this.recognitionResult.recommendation_score
			console.log('原始评分:', rawScore, '类型:', typeof rawScore)
			// 尝试不同的转换方法
			const score1 = parseInt(rawScore)
			const score2 = Number(rawScore)
			const score3 = parseFloat(rawScore)
			console.log('parseInt转换:', score1)
			console.log('Number转换:', score2)
			console.log('parseFloat转换:', score3)
			// 使用Number转换，确保得到正确的数字
			const score = Number(rawScore)
			console.log('最终使用的评分:', score, '类型:', typeof score)
			// 确保评分在1-10之间
			const finalScore = Math.max(0, Math.min(10, Math.floor(score)))
			console.log('最终评分:', finalScore)
			return finalScore
		},
		// 生成星星数组，确保i是数字类型
		stars() {
			const starsArray = []
			for (let i = 1; i <= 10; i++) {
				starsArray.push(i)
			}
			return starsArray
		}
	},
	onLoad(options) {
		// 获取传递的记录ID
		if (options.recordId) {
			this.recordId = options.recordId
			this.loadResult()
		} else {
			// 从本地存储中获取结果数据
			try {
				const result = uni.getStorageSync('recognitionResult')
				console.log('从本地存储获取的数据:', result)
				// 检查数据是否有效
				if (result && result.food_name) {
					this.recognitionResult = result
					this.loading = false
					// 清除本地存储中的数据，避免下次误读
					uni.removeStorageSync('recognitionResult')
				} else {
					this.error = '数据格式错误'
					this.loading = false
				}
			} catch (e) {
				console.error('数据解析失败:', e)
				this.error = '数据解析失败'
				this.loading = false
			}
		}
	},
	methods: {
		loadResult() {
			if (!this.recordId) {
				this.error = '缺少记录ID'
				this.loading = false
				return
			}
			
			this.loading = true
			this.error = null
			
			const token = uni.getStorageSync('token')
			if (!token) {
				this.error = '请先登录'
				this.loading = false
				return
			}
			
			// 这里应该调用获取单个记录的API
			// 暂时从历史记录中查找
			uni.request({
				url: 'http://127.0.0.1:8000/api/food/history/',
				method: 'GET',
				header: {
					'Authorization': `Bearer ${token}`
				},
				success: (response) => {
					if (response.statusCode === 200 && Array.isArray(response.data)) {
							console.log('API返回的数据:', response.data)
							const record = response.data.find(item => item.id == this.recordId)
							if (record) {
								console.log('找到的记录:', record)
								console.log('记录的recommendation_score:', record.recommendation_score, '类型:', typeof record.recommendation_score)
								this.recognitionResult = record
							} else {
								this.error = '记录不存在'
							}
						} else {
							this.error = '获取数据失败'
							console.log('API返回的状态码:', response.statusCode)
							console.log('API返回的数据:', response.data)
						}
					this.loading = false
				},
				fail: (error) => {
					this.error = '网络错误，请稍后重试'
					this.loading = false
				}
			})
		},
		
		formatDate(dateString) {
			if (!dateString) return ''
			const date = new Date(dateString)
			const year = date.getFullYear()
			const month = String(date.getMonth() + 1).padStart(2, '0')
			const day = String(date.getDate()).padStart(2, '0')
			return `${year}年${month}月${day}日`
		},
		
		getImageUrl(imagePath) {
			if (!imagePath) {
				return '/static/food-default.png'
			}
			// 构建完整的图片 URL
			return `http://127.0.0.1:8000/media/${imagePath}`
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

.result-container {
	flex: 1;
	background-color: var(--background-light);
	padding-bottom: 40rpx;
}



.result-content {
	padding: 30rpx 20rpx;
}

/* 基本信息区域 */
.basic-info-section {
	display: flex;
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 20rpx;
	box-shadow: var(--card-shadow);
	margin-bottom: 20rpx;
}

.image-area {
	flex-shrink: 0;
	margin-right: 20rpx;
}

.food-image {
	width: 120rpx;
	height: 120rpx;
	border-radius: 10rpx;
}

.info-area {
	flex: 1;
	display: flex;
	flex-direction: column;
	justify-content: center;
}

.food-name {
	font-size: 32rpx;
	font-weight: bold;
	color: var(--text-primary);
	margin-bottom: 10rpx;
}

.sugar-content {
	font-size: 24rpx;
	color: var(--text-secondary);
}

/* 评分区域 */
.score-section {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 25rpx;
	box-shadow: var(--card-shadow);
	margin-bottom: 20rpx;
	display: flex;
	align-items: center;
}

.score-title {
	font-size: 26rpx;
	font-weight: bold;
	color: var(--text-primary);
	margin-right: 20rpx;
}

.stars-container {
	flex: 1;
	display: flex;
	align-items: center;
}

.star {
	margin-right: 10rpx;
}

.star-icon {
	font-size: 36rpx;
	color: #FFD700;
}

.star-empty {
	color: #E5E5E5;
}

.star-half {
	color: #FFD700;
}

.star-full {
	color: #FFD700;
}

.score-text {
	font-size: 24rpx;
	color: var(--text-secondary);
	margin-left: 15rpx;
}

/* 推荐理由区域 */
.reason-section {
	margin-bottom: 20rpx;
}

.reason-title {
	font-size: 26rpx;
	font-weight: bold;
	color: var(--text-primary);
	margin-bottom: 15rpx;
	display: block;
}

.reason-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 25rpx;
	box-shadow: var(--card-shadow);
}

.reason-content {
	font-size: 24rpx;
	color: var(--text-secondary);
	line-height: 1.6;
}

/* 日期区域 */
.date-section {
	display: flex;
	justify-content: center;
	margin-top: 20rpx;
}

.date-text {
	font-size: 20rpx;
	color: var(--text-light);
	text-align: center;
}

.error-section {
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	padding: 100rpx 40rpx;
}

.error-icon {
	width: 100rpx;
	height: 100rpx;
	margin-bottom: 30rpx;
	opacity: 0.5;
}

.error-text {
	font-size: 24rpx;
	color: var(--text-secondary);
	margin-bottom: 40rpx;
	text-align: center;
}

.retry-btn {
	width: 200rpx;
	height: 70rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border-radius: 10rpx;
	font-size: 24rpx;
	border: none;
}
</style>