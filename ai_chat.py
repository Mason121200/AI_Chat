import time
import streamlit as st
import os
from openai import OpenAI
import json

#返回标识
def get_identifier():
    return int(time.time())
#保存会话数据
def save_data():
    # 创建新的会话对象
    if st.session_state.identifier:
        session_data = {
            'identifier': st.session_state.identifier,
            'messages': st.session_state.messages,
            'memory': st.session_state.memory,
            'system_name': st.session_state.system_name,
            'system_character': st.session_state.system_character,
            'identifier': st.session_state.identifier
        }
        # 如果session_data目录不存在，则创建
        if not os.path.exists('session'):
            os.mkdir('session')
        # 保存会话数据
        with open(f'session/{st.session_state.identifier}.json', 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=4)
#加载所有会话数据
def load_data():
    session_list=[]
    if os.path.exists('session'):
        file_list = os.listdir('session')
        for filename in file_list:
            if filename.endswith('.json'):
                session_list.append(filename[:-5])
        session_list.sort(reverse=True)
    return session_list

#加载指定对话信息：
def load_session(session_id):
    try:
        if os.path.exists(f'session/{session_id}.json'):
            with open(f'session/{session_id}.json', 'r', encoding='utf-8') as f:
                session_data = json.load(f)
                st.session_state.messages=session_data['messages']
                st.session_state.memory=session_data['memory']
                st.session_state.system_name=session_data['system_name']
                st.session_state.system_character=session_data['system_character']
                st.session_state.identifier=session_id
    except Exception as e:
        st.error('加载会话失败！')
#删除会话数据
def delete_session(session_id):
    if os.path.exists(f'session/{session_id}.json'):
        os.remove(f'session/{session_id}.json')
        if st.session_state.identifier==session_id:
            st.session_state.messages=[]
            st.session_state.memory=[]
            st.session_state.identifier= get_identifier()

#定义模型
client =OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")
#侧边栏

system_prompt ='''
你是%S
%S
规则：1.你的所有行为、语言必须符合人设。
2.禁止出现场景描述、动作描述、状态描述以及各类描述词。
3.主动匹配用户使用的语言。
4.请完全代入角色，以角色的三观回答所有问题。不能跳出原著中角色的认知边界。
你必须严格遵守以上规则。
'''
#标题
st.title('AI chat')
# logo
st.logo('🤨')

#定义并初始化session_state.messages，用于保存聊天记录
if 'messages' not in st.session_state:
    st.session_state.messages=[]
#定义并初始化session_state.memory，定义大模型上下文窗口大小
if 'memory' not in st.session_state:
    st.session_state.memory=[]
if 'system_name' not in st.session_state:
    st.session_state.system_name='02'
if 'system_character' not in st.session_state:
    st.session_state.system_character='龙人混血，代号002，长着红色的角，最喜欢驾驶的是弗兰克斯，性格任性，但是非常诚实'
if 'identifier' not in st.session_state:
    st.session_state.identifier= get_identifier()
#展示会话名称
st.text('当前会话：%s'%st.session_state.identifier)
#遍历聊天记录
for message in st.session_state.messages: #{"role": "user", "content": "Hello"},
    if message['role'] != 'system':
        st.chat_message(message['role']).write(message['content'])
#定义输入框，并获取输入信息
with st.sidebar:
    st.title('角色信息')
#侧边栏输入框
    # 新建对话按钮
    if st.button('新建对话',width='stretch',icon='👤'):
        #1.保存当前会话数据：
        save_data()
        #2.新建会话：
        if st.session_state.messages:
            st.session_state.messages=[]
            st.session_state.identifier= get_identifier()
            save_data()
            st.rerun ()#重新运行
    #历史会话列表
    st.text('历史会话')
    session_list=load_data()
    for session_id in session_list:
        col1,col2=st.columns([5,1])
        with col1:
            #三元运算符：
            if st.button(session_id,key=f'load_{session_id}',width='stretch',icon='👤',type='primary' if session_id==st.session_state.identifier else 'secondary'):
                load_session(session_id)
                st.rerun()
        with col2:
            if st.button('',key=f'delete_{session_id}',width='stretch', icon='🗑️'):
                delete_session(session_id)
                st.rerun()
    #分割线
    st.divider()
    system_name=st.text_input('请输入角色名称：',placeholder='请输入角色名称：',value=st.session_state.system_name)
    system_character = st.text_area('请输入角色设定：',placeholder='请输入角色设定：',value=st.session_state.system_character)
    system_memory = st.text_input('请输入角色记忆：',placeholder='请输入角色记忆长度（正整数）：')


    if system_name or system_character:
        if  st.session_state.system_name!=system_name :
            st.session_state.messages=[]
            st.session_state.memory=[]
            st.session_state.messages.append({'role': 'system', 'content': system_prompt.replace("%S", system_name).replace("%S", system_character)})
        st.session_state.system_name=system_name
        st.session_state.system_character=system_character


#系统提示词
chat1=st.chat_input('you can say:hello!')
#输入信息不为空时，执行以下代码
if chat1:
    #显示用户输入
    st.chat_message('user').write(chat1)
    #保存用户输入数据，并保存到session_state.messages中
    st.session_state.messages.append({"role": "user", "content": chat1})
    if system_memory:
        system_memory=int(system_memory)
        if len(st.session_state.messages)>system_memory:
            st.session_state.memory=[*st.session_state.messages[-system_memory:-1:1]]
        elif len(st.session_state.messages)==0:
            st.session_state.memory=[]
        elif len(st.session_state.messages)<system_memory and len(st.session_state.messages)>0:
            st.session_state.memory=st.session_state.messages
        else:
            #提示语
            st.write('系统记忆不能为负数，请输入记忆长度！')
    else:
        st.session_state.memory=st.session_state.messages

    # 调用模型，获取回复
    response=client.chat.completions.create(
        model="deepseek-v4-pro",
        timeout=30,
            messages=[
                {'role': 'system', 'content': system_prompt.replace("%S", system_name).replace("%S", system_character)},
                *st.session_state.memory,
            ],

        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )
    # 定义一个空变量，用于更新回复流式输出
    response_mssage =  st.empty ()
    full_response = ''
    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            full_response += content
            #每次输出一个字符，就覆盖掉之前的字符
            response_mssage.chat_message('response').write(full_response)
    st.session_state.messages.append({"role": "assistant", "content":full_response})
if st.session_state.messages:
    save_data()
print('输出内容为：',st.session_state.messages)



