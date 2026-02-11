<template>
	<view class="health-record-container">
		<view class="health-record-header">
			<image src="/static/logo.png" class="header-logo"></image>
			<text class="header-title">健康档案</text>
		</view>
		
		<view class="form-section">
			<view class="form-card">
				<view class="form-item">
					<text class="label">姓名</text>
					<input 
						type="text" 
						v-model="healthRecord.name" 
						placeholder="请输入姓名"
						class="input"
					>
						</input>
				</view>
				
				<view class="form-item">
					<text class="label">性别</text>
					<view class="gender-toggle">
						<text 
							:class="['toggle-btn', { active: healthRecord.gender === '男' }]"
							@click="healthRecord.gender = '男'"
						>
							男
						</text>
						<text 
							:class="['toggle-btn', { active: healthRecord.gender === '女' }]"
							@click="healthRecord.gender = '女'"
						>
							女
						</text>
					</view>
				</view>
				
				<view class="form-item">
					<text class="label">身高 (cm)</text>
					<input 
						type="number" 
						v-model="healthRecord.height" 
						placeholder="请输入身高"
						class="input"
					>
						</input>
				</view>
				
				<view class="form-item">
					<text class="label">体重 (kg)</text>
					<input 
						type="number" 
						v-model="healthRecord.weight" 
						placeholder="请输入体重"
						class="input"
					>
						</input>
				</view>
				
				<view class="form-item">
					<text class="label">糖尿病类型</text>
					<view class="diabetes-type-toggle">
						<text 
							:class="['toggle-btn', { active: healthRecord.diabetes_type === '1型' }]"
							@click="healthRecord.diabetes_type = '1型'"
						>
							1型
						</text>
						<text 
							:class="['toggle-btn', { active: healthRecord.diabetes_type === '2型' }]"
							@click="healthRecord.diabetes_type = '2型'"
						>
							2型
						</text>
					</view>
				</view>
				
				<view class="form-item">
					<text class="label">诊断日期</text>
					<picker mode="date" :value="diagnosisDate" @change="handleDiagnosisDateChange">
						<view class="picker-container">
							<text>{{ diagnosisDate || '请选择诊断日期' }}</text>
							<text class="picker-arrow">▼</text>
						</view>
					</picker>
				</view>
				
				<view class="form-item">
					<text class="label">空腹血糖范围</text>
					<input 
						type="text" 
						v-model="healthRecord.fasting_blood_sugar_range" 
						placeholder="如：3.9-6.1 mmol/L"
						class="input"
					>
						</input>
				</view>
				
				<view class="form-item">
					<text class="label">餐后血糖范围</text>
					<input 
						type="text" 
						v-model="healthRecord.postprandial_blood_sugar_range" 
						placeholder="如：4.4-7.8 mmol/L"
						class="input"
					>
						</input>
				</view>
				
				<view class="form-item">
					<text class="label">并发症</text>
					<textarea 
						v-model="healthRecord.complications" 
						placeholder="请输入并发症（如有）"
						class="textarea"
						rows="3"
					>
						</textarea>
				</view>
				
				<button type="primary" class="save-btn" @click="saveHealthRecord">保存健康档案</button>
			</view>
		</view>
	</view>
</template>

<script>
export default {
	data() {
		return {
			healthRecord: {
				name: '',
				gender: '',
				height: '',
				weight: '',
				diabetes_type: '',
				diagnosis_date: '',
				fasting_blood_sugar_range: '',
				postprandial_blood_sugar_range: '',
				complications: ''
			},
			diagnosisDate: ''
		}
	},
	mounted() {
		this.loadHealthRecord()
	},
	methods: {
		// 加载健康档案
		loadHealthRecord() {
			const token = uni.getStorageSync('token')
			if (!token) {
				uni.showToast({
					title: '请先登录',
					icon: 'none'
				})
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/health-record/',
				method: 'GET',
				header: {
					'Authorization': `Bearer ${token}`
				},
				success: (res) => {
					if (res.statusCode === 200 && res.data) {
						this.healthRecord = {
							name: res.data.name || '',
							gender: res.data.gender || '',
							height: res.data.height || '',
							weight: res.data.weight || '',
							diabetes_type: res.data.diabetes_type || '',
							diagnosis_date: res.data.diagnosis_date || '',
							fasting_blood_sugar_range: res.data.fasting_blood_sugar_range || '',
							postprandial_blood_sugar_range: res.data.postprandial_blood_sugar_range || '',
							complications: res.data.complications || ''
						}
						// 格式化诊断日期
						if (res.data.diagnosis_date) {
							const date = new Date(res.data.diagnosis_date)
							this.diagnosisDate = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
						}
					} else {
						// API调用失败时使用空白数据
						this.healthRecord = {
							name: '',
							gender: '',
							height: '',
							weight: '',
							diabetes_type: '',
							diagnosis_date: '',
							fasting_blood_sugar_range: '',
							postprandial_blood_sugar_range: '',
							complications: ''
						}
					}
				},
				fail: (err) => {
					console.error('加载健康档案失败:', err)
					// 网络错误时使用空白数据
					this.healthRecord = {
						name: '',
						gender: '',
						height: '',
						weight: '',
						diabetes_type: '',
						diagnosis_date: '',
						fasting_blood_sugar_range: '',
						postprandial_blood_sugar_range: '',
						complications: ''
					}
				}
			})
		},
		
		// 诊断日期选择变化
		handleDiagnosisDateChange(e) {
			this.diagnosisDate = e.detail.value
			this.healthRecord.diagnosis_date = e.detail.value
		},
		
		// 保存健康档案
		saveHealthRecord() {
			const token = uni.getStorageSync('token')
			if (!token) {
				uni.showToast({
					title: '请先登录',
					icon: 'none'
				})
				return
			}
			
			uni.request({
				url: 'http://127.0.0.1:8000/api/health-record/',
				method: 'PUT',
				header: {
					'Content-Type': 'application/json',
					'Authorization': `Bearer ${token}`
				},
				data: {
					name: this.healthRecord.name,
					gender: this.healthRecord.gender,
					height: this.healthRecord.height,
					weight: this.healthRecord.weight,
					diabetes_type: this.healthRecord.diabetes_type,
					diagnosis_date: this.healthRecord.diagnosis_date,
					fasting_blood_sugar_range: this.healthRecord.fasting_blood_sugar_range,
					postprandial_blood_sugar_range: this.healthRecord.postprandial_blood_sugar_range,
					complications: this.healthRecord.complications
				},
				success: (res) => {
					if (res.statusCode === 200) {
						uni.showToast({
							title: '健康档案保存成功',
							icon: 'success'
						})
					} else {
						uni.showToast({
							title: '健康档案保存失败',
							icon: 'none'
						})
					}
				},
				fail: (err) => {
					console.error('保存健康档案失败:', err)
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

.health-record-container {
	padding: 20rpx;
	padding-bottom: 100rpx;
	background-color: var(--background-light);
}

.health-record-header {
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

.form-section {
	padding: 0 20rpx;
}

.form-card {
	background-color: #FFFFFF;
	border-radius: 15rpx;
	padding: 30rpx;
	box-shadow: var(--card-shadow);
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

.textarea {
	width: 100%;
	min-height: 150rpx;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 20rpx;
	font-size: 26rpx;
	border: 1rpx solid var(--border-color);
	box-sizing: border-box;
	resize: none;
}

.gender-toggle,
.diabetes-type-toggle {
	display: flex;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 5rpx;
	border: 1rpx solid var(--border-color);
}

.toggle-btn {
	flex: 1;
	text-align: center;
	border-radius: 8rpx;
	font-size: 26rpx;
	color: var(--text-secondary);
	transition: all 0.3s;
	padding: 15rpx 0;
}

.toggle-btn.active {
	background-color: var(--theme-color);
	color: #FFFFFF;
}

.picker-container {
	display: flex;
	align-items: center;
	background-color: var(--background-light);
	border-radius: 10rpx;
	padding: 0 20rpx;
	height: 75rpx;
	justify-content: space-between;
	border: 1rpx solid var(--border-color);
	box-sizing: border-box;
}

.picker-arrow {
	font-size: 20rpx;
	opacity: 0.6;
}

.save-btn {
	width: 100%;
	height: 75rpx;
	background-color: var(--theme-color);
	color: #FFFFFF;
	border-radius: 10rpx;
	font-size: 26rpx;
	font-weight: 500;
	margin-top: 30rpx;
}
</style>