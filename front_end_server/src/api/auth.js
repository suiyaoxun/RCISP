// src/api/auth.js
import { API_HOST } from '@/constant'
import ajax from '$ui/utils/ajax'

export const REAL_LOGIN = API_HOST + '/login'

export function realLogin(data, options) {
  return ajax({
    method: 'post',
    data: data,
    url: REAL_LOGIN,
    ...options
  })
}