#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
青少年情绪疏导对话小程序 - 网页版
基于Flask框架的Web应用
"""

import json
import os
import sys
import threading
import time
import webbrowser

from flask import Flask, jsonify, render_template, request

from emotion_chatbot import EmotionChatbot

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# 全局聊天机器人实例
chatbot = EmotionChatbot()

@app.route('/')
def index():
    """主页路由"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """聊天API路由"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'success': False,
                'error': '消息不能为空'
            })
        
        # 处理特殊命令（优先处理）
        if user_message.lower() in ['退出', '结束', 'quit', 'exit']:
            response = {
                'message': "谢谢你的分享，希望我们的对话对你有帮助。\n记住，你并不孤单，有需要时可以寻求专业帮助。\n祝你心情愉快，再见！",
                'is_ending': True
            }
            return jsonify({
                'success': True,
                'response': response
            })
        elif user_message.lower() == '重置':
            chatbot.reset_conversation()
            response = {
                'message': "对话已重置，我们可以重新开始。",
                'is_ending': False
            }
            return jsonify({
                'success': True,
                'response': response
            })
        
        # 检查是否是选择选项（A/B/C/D）
        if user_message.upper() in ['A', 'B', 'C', 'D']:
            # 获取用户选择后的具体回答内容（如果存在）
            choice_response = chatbot.get_choice_response(user_message.upper())
            response = {
                'message': choice_response,
                'is_ending': False,
                'emotion_type': '选择回复',
                'match_score': 1.0,
                'has_choices': False
            }
            return jsonify({
                'success': True,
                'response': response
            })
        
        # 检查是否是用户对之前选项的具体回答（包含选项关键词）
        elif chatbot.is_following_up_choice(user_message):
            # 根据用户的具体回答内容提供个性化建议
            personalized_response = chatbot.handle_choice_follow_up(user_message)
            response = {
                'message': personalized_response,
                'is_ending': False,
                'emotion_type': '个性化建议',
                'match_score': 1.0,
                'has_choices': True  # 继续提供选择
            }
            return jsonify({
                'success': True,
                'response': response
            })
        else:
            # 正常对话
            bot_response = chatbot.chat(user_message)
            response = {
                'message': bot_response,
                'is_ending': False
            }
        
        # 检测情绪类型（用于前端显示）
        emotion_type, match_score = chatbot.detect_emotion(user_message)
        response['emotion_type'] = emotion_type
        response['match_score'] = round(match_score, 2)
        # 检查回复中是否包含选择建议
        response['has_choices'] = 'A)' in response['message'] and 'B)' in response['message']
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"服务器错误详情: {error_detail}")
        return jsonify({
            'success': False,
            'error': f'服务器处理异常: {str(e)}'
        })

@app.route('/api/emotion-info')
def get_emotion_info():
    """获取情绪信息API"""
    return jsonify({
        'emotion_scenarios': list(chatbot.emotion_scenarios.keys()),
        'description': '青少年情绪疏导对话小程序'
    })

@app.errorhandler(404)
def page_not_found(e):
    """404错误处理"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    """500错误处理"""
    return render_template('500.html'), 500

# 全局标志，确保浏览器只打开一次
browser_opened = False

def open_browser():
    """延迟打开浏览器 - 只打开一个窗口"""
    global browser_opened
    if browser_opened:  # 如果已经打开过，直接返回
        return
    
    try:
        time.sleep(3)  # 增加等待时间到3秒
        print("正在自动打开浏览器...")
        # 使用open_new_tab而不是open_new，避免重复打开
        webbrowser.open_new_tab('http://localhost:5000')
        browser_opened = True  # 设置标志为已打开
        print("浏览器已打开！如果未自动打开，请手动访问 http://localhost:5000")
    except Exception as e:
        print(f"自动打开浏览器失败: {e}")
        print("请手动访问: http://localhost:5000")

def should_open_browser():
    """判断是否应该打开浏览器 - 避免Flask debug模式重复打开"""
    # 只在主进程中打开浏览器，避免子进程重复打开
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        return False
    
    # 检查是否是第一次运行（避免debug模式重启时的重复打开）
    if getattr(sys, 'frozen', False):
        # 如果是打包后的exe，直接打开
        return True
    else:
        # 如果是脚本运行，检查是否是主进程
        import multiprocessing
        if multiprocessing.current_process().name == 'MainProcess':
            return True
    return False

if __name__ == '__main__':
    # 创建templates文件夹如果不存在
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # 创建static文件夹如果不存在
    if not os.path.exists('static'):
        os.makedirs('static')
        os.makedirs('static/css')
        os.makedirs('static/js')
        os.makedirs('static/images')
    
    print("启动青少年情绪疏导对话小程序 - 网页版")
    print("访问 http://localhost:5000 开始使用")
    
    # 在新线程中延迟打开浏览器 - 只打开一次
    if should_open_browser():
        # 使用更严格的条件判断，避免debug模式重复打开
        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()
    
    app.run(debug=True, host='0.0.0.0', port=5000)