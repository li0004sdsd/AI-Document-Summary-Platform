import request from '@/utils/request'

export function getMembershipPlans() {
  return request({
    url: '/payments/plans/',
    method: 'get'
  })
}

export function createOrder(data) {
  return request({
    url: '/payments/order/create/',
    method: 'post',
    data
  })
}

export function getOrderStatus(orderId) {
  return request({
    url: `/payments/order/${orderId}/status/`,
    method: 'get'
  })
}

export function getOrders(params) {
  return request({
    url: '/payments/orders/',
    method: 'get',
    params
  })
}

export function simulatePayment(orderId) {
  return request({
    url: `/payments/order/${orderId}/simulate/`,
    method: 'post'
  })
}
