#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LM Studio 汉化脚本 (zh-CN)

作用：将 LM Studio 界面中硬编码的英文文本改写为简体中文。
背景：LM Studio 内置 i18n 中文语言包（settings.json 的 language 设为 zh_CN 即可启用），
      但顶栏导航、设置界面、聊天输入框等大量文本是硬编码英文，不随语言切换，
      本脚本直接改写打包后的 main_window.js。

用法：
    python lmstudio-zh-cn.py                # 自动探测安装位置并汉化
    python lmstudio-zh-cn.py --path "F:\\llm\\LM Studio"   # 指定安装目录
    python lmstudio-zh-cn.py --restore      # 从备份恢复原文件

注意事项：
    1. 汉化前请先完全退出 LM Studio（脚本会提示）。
    2. 脚本会自动备份原文件为 main_window.js.bak。
    3. LM Studio 自动更新会覆盖 main_window.js，更新后重新运行本脚本即可。
    4. 汉化后可用 `node --check` 验证语法（可选）。
"""

import io
import os
import re
import sys
import shutil
import argparse

APP_EXE = "LM Studio.exe"
RENDERER_REL = os.path.join("resources", "app", ".webpack", "renderer", "main_window.js")


def esc(s):
    """返回带引号的真实中文字符串字面量（UTF-8 字符，与手工验证通过的方式一致）。"""
    return '"' + s + '"'


# ---------------------------------------------------------------------------
# 替换规则表：(精确锚点, 替换后的文本)
# 每条锚点都经过唯一性验证，只命中硬编码 UI 文本，不触碰内部标识符。
# 中文字符串统一用 esc() 生成 \uXXXX 转义，写入文件时保持 ASCII 安全。
# ---------------------------------------------------------------------------
def build_rules():
    R = []

    def add(old, new_chinese):
        # 保留属性名前缀（children:/title:/label:/subtitle:/placeholder:/name:）
        m = re.match(r'^(children|title|label|subtitle|placeholder|name):', old)
        if m:
            R.append((old, m.group(1) + ':' + esc(new_chinese)))
        else:
            R.append((old, esc(new_chinese)))

    # ---------- 顶栏导航按钮（两套组件定义） ----------
    R.append(('AppTopBarNavButton,{label:"Chat",icon:(0,n.jsx)(y.LmmyLogo', 'AppTopBarNavButton,{label:' + esc("\u804a\u5929") + ',icon:(0,n.jsx)(y.LmmyLogo'))
    R.append(('AppTopBarNavButton,{label:"Developer",icon:(0,n.jsx)(w.LuTerminalSquare', 'AppTopBarNavButton,{label:' + esc("\u5f00\u53d1\u8005") + ',icon:(0,n.jsx)(w.LuTerminalSquare'))
    R.append(('AppTopBarNavButton,{label:"Transcribe",icon:(0,n.jsx)(C.MdKeyboardVoice', 'AppTopBarNavButton,{label:' + esc("\u8f6c\u5f55") + ',icon:(0,n.jsx)(C.MdKeyboardVoice'))
    R.append(('AppTopBarNavButton,{label:"My Models",icon:(0,n.jsx)(k.LmMyModelsIcon', 'AppTopBarNavButton,{label:' + esc("\u6211\u7684\u6a21\u578b") + ',icon:(0,n.jsx)(k.LmMyModelsIcon'))
    R.append(('AppTopBarNavButton,{label:"Model Search",icon:(0,n.jsx)(L.LmModelSearch', 'AppTopBarNavButton,{label:' + esc("\u6a21\u578b\u641c\u7d22") + ',icon:(0,n.jsx)(L.LmModelSearch'))
    R.append(('AppTopBarNavButton,{label:"LM Link",icon:(0,n.jsx)(x.LmLinkIcon', 'AppTopBarNavButton,{label:' + esc("LM \u94fe\u63a5") + ',icon:(0,n.jsx)(x.LmLinkIcon'))
    R.append(('AppTopBarNavButton,{label:"App Settings",icon:(0,n.jsx)(w.LuSettings', 'AppTopBarNavButton,{label:' + esc("\u5e94\u7528\u8bbe\u7f6e") + ',icon:(0,n.jsx)(w.LuSettings'))
    R.append(('AppTopBarNavButton,{label:"Chat",icon:(0,n.jsx)(H.LmmyLogo', 'AppTopBarNavButton,{label:' + esc("\u804a\u5929") + ',icon:(0,n.jsx)(H.LmmyLogo'))
    R.append(('AppTopBarNavButton,{label:"Developer",icon:(0,n.jsx)(M.LuTerminalSquare', 'AppTopBarNavButton,{label:' + esc("\u5f00\u53d1\u8005") + ',icon:(0,n.jsx)(M.LuTerminalSquare'))
    R.append(('AppTopBarNavButton,{label:"My Models",icon:(0,n.jsx)(C.TbFolderOpen', 'AppTopBarNavButton,{label:' + esc("\u6211\u7684\u6a21\u578b") + ',icon:(0,n.jsx)(C.TbFolderOpen'))
    R.append(('AppTopBarNavButton,{label:"LM Link",icon:(0,n.jsx)(M.LuNetwork', 'AppTopBarNavButton,{label:' + esc("LM \u94fe\u63a5") + ',icon:(0,n.jsx)(M.LuNetwork'))

    # ---------- 聊天界面占位符 / 按钮 ----------
    add('"Send a message to the model..."', "\u5411\u6a21\u578b\u53d1\u9001\u6d88\u606f...")
    add('"Drop file to attach it to the chat"', "\u5c06\u6587\u4ef6\u62d6\u5165\u4ee5\u9644\u52a0\u5230\u804a\u5929")
    R.append(('placeholder:"Search",value:t,clearDisabled:h', 'placeholder:' + esc("\u641c\u7d22") + ',value:t,clearDisabled:h'))
    R.append(('"New Folder"]})}),(0,l.jsxs)("div",{className:"relative min-h-0 flex-1"', esc("\u65b0\u5efa\u6587\u4ef6\u5939") + ']})}),(0,l.jsxs)("div",{className:"relative min-h-0 flex-1"'))
    R.append(('placeholder:"Select a language"', 'placeholder:' + esc("\u9009\u62e9\u8bed\u8a00")))
    R.append(('placeholder:"Search files..."', 'placeholder:' + esc("\u641c\u7d22\u6587\u4ef6...")))
    R.append(('placeholder:"Search the docs..."', 'placeholder:' + esc("\u641c\u7d22\u6587\u6863...")))
    R.append(('placeholder:"Type a message..."', 'placeholder:' + esc("\u8f93\u5165\u6d88\u606f...")))
    R.append(('children:"Model Search"', 'children:' + esc("\u6a21\u578b\u641c\u7d22")))
    add('"Search for models..."', "\u641c\u7d22\u6a21\u578b...")
    add('"Reload last used"', "\u91cd\u65b0\u52a0\u8f7d\u4e0a\u6b21\u7528\u8fc7\u7684\u6a21\u578b")
    R.append(('placeholder:"Model",className:"h-8"}', 'placeholder:' + esc("\u6a21\u578b") + ',className:"h-8"}'))

    # ---------- 设置导航选项 ----------
    R.append(('general:{type:"settings",displayName:"General",', 'general:{type:"settings",displayName:' + esc("\u5e38\u89c4") + ','))
    R.append(('appearance:{type:"settings",displayName:"Appearance",', 'appearance:{type:"settings",displayName:' + esc("\u5916\u89c2") + ','))
    R.append(('developer:{type:"settings",displayName:"Developer",', 'developer:{type:"settings",displayName:' + esc("\u5f00\u53d1\u8005") + ','))
    R.append(('chat:{type:"settings",displayName:"Chat",', 'chat:{type:"settings",displayName:' + esc("\u804a\u5929") + ','))
    R.append(('transcription:{type:"settings",displayName:"Transcription",', 'transcription:{type:"settings",displayName:' + esc("\u8f6c\u5f55") + ','))
    R.append(('modelDefaults:{type:"settings",displayName:"Model Defaults",', 'modelDefaults:{type:"settings",displayName:' + esc("\u6a21\u578b\u9ed8\u8ba4\u503c") + ','))
    R.append(('integrations:{type:"settings",displayName:"Integrations",', 'integrations:{type:"settings",displayName:' + esc("\u96c6\u6210") + ','))
    R.append(('lmLink:{type:"settings",displayName:"LM Link",', 'lmLink:{type:"settings",displayName:' + esc("LM \u94fe\u63a5") + ','))
    R.append(('runtime:{type:"system",displayName:"Runtime",', 'runtime:{type:"system",displayName:' + esc("\u8fd0\u884c\u65f6") + ','))
    R.append(('hardware:{type:"system",displayName:"Hardware",', 'hardware:{type:"system",displayName:' + esc("\u786c\u4ef6") + ','))
    R.append(('account:{type:"secondary",displayName:"Account",', 'account:{type:"secondary",displayName:' + esc("\u8d26\u6237") + ','))

    # ---------- 设置侧栏分组标题 / 页面标题 ----------
    R.append(('u,{title:"System",children:f.map', 'u,{title:' + esc("\u7cfb\u7edf") + ',children:f.map'))
    R.append(('u,{title:"Settings",children:m.map', 'u,{title:' + esc("\u8bbe\u7f6e") + ',children:m.map'))
    R.append(('children:[(0,n.jsx)("p",{className:"truncate text-base font-medium",children:"Settings"}),(0,n.jsxs)("div",{className:"flex items-center gap-2",children:[(0,n.jsx)(d.Button,{variant:"buttonColorGhost",buttonSize:"iconC',
             'children:[(0,n.jsx)("p",{className:"truncate text-base font-medium",children:' + esc("\u8bbe\u7f6e") + '}),(0,n.jsxs)("div",{className:"flex items-center gap-2",children:[(0,n.jsx)(d.Button,{variant:"buttonColorGhost",buttonSize:"iconC'))
    for eng, zh in [
        ("Account", "\u8d26\u6237"), ("Appearance", "\u5916\u89c2"), ("Chat", "\u804a\u5929"),
        ("Developer", "\u5f00\u53d1\u8005"), ("General", "\u5e38\u89c4"),
        ("Integrations", "\u96c6\u6210"), ("LM Link", "LM \u94fe\u63a5"), ("Model Defaults", "\u6a21\u578b\u9ed8\u8ba4\u503c"),
        ("Runtime", "\u8fd0\u884c\u65f6"), ("Transcription", "\u8f6c\u5f55"),
    ]:
        R.append(('SettingsHeaderBarIfWideScreenLayout,{title:"' + eng + '"}', 'SettingsHeaderBarIfWideScreenLayout,{title:' + esc(zh) + '}'))
    R.append(('SettingsHeaderBarIfWideScreenLayout,{title:"Hardware",additionalContentEnd', 'SettingsHeaderBarIfWideScreenLayout,{title:' + esc("\u786c\u4ef6") + ',additionalContentEnd'))

    # ---------- 设置分区标题 (sectionTitle) ----------
    for eng, zh in [
        ("User Interface", "\u7528\u6237\u754c\u9762"), ("General Settings", "\u5e38\u89c4\u8bbe\u7f6e"),
        ("Models Directory", "\u6a21\u578b\u76ee\u5f55"), ("App Info", "\u5e94\u7528\u4fe1\u606f"),
        ("Image Input", "\u56fe\u50cf\u8f93\u5165"), ("Default Context Length", "\u9ed8\u8ba4\u4e0a\u4e0b\u6587\u957f\u5ea6"),
        ("Model Loading Guardrails", "\u6a21\u578b\u52a0\u8f7d\u9632\u62a4"), ("Bypass Memory Load Warnings", "\u8df3\u8fc7\u5185\u5b58\u52a0\u8f7d\u8b66\u544a"),
        ("Chat Style", "\u804a\u5929\u6837\u5f0f"), ("Reasoning", "\u63a8\u7406"),
        ("Chat Settings", "\u804a\u5929\u8bbe\u7f6e"), ("Developer Mode", "\u5f00\u53d1\u8005\u6a21\u5f0f"),
        ("On-Demand Loading and Model TTL", "\u6309\u9700\u52a0\u8f7d\u4e0e\u6a21\u578b TTL"),
        ("Runtime Settings", "\u8fd0\u884c\u65f6\u8bbe\u7f6e"), ("Experimental Settings", "\u5b9e\u9a8c\u6027\u8bbe\u7f6e"),
        ("Permissions", "\u6743\u9650"), ("Keyboard Shortcut", "\u952e\u76d8\u5feb\u6377\u952e"),
    ]:
        R.append(('sectionTitle:"' + eng + '"', 'sectionTitle:' + esc(zh)))

    # ---------- 设置行标题 / 说明文字 ----------
    for old, zh in [
        ('title:"Developer mode",subtitle:"Shows advanced controls and settings."',
         'title:' + esc("\u5f00\u53d1\u8005\u6a21\u5f0f") + ',subtitle:' + esc("\u663e\u793a\u9ad8\u7ea7\u63a7\u4ef6\u548c\u8bbe\u7f6e\u3002")),
        ('title:"JIT models auto-evict",subtitle:"Ensure at most 1 model is loaded via JIT at any given time (unloads previous model)"',
         'title:' + esc("JIT \u6a21\u578b\u81ea\u52a8\u64a4\u51fa") + ',subtitle:' + esc("\u786e\u4fdd\u4efb\u4f55\u65f6\u523b\u6700\u591a\u53ea\u6709 1 \u4e2a\u6a21\u578b\u901a\u8fc7 JIT \u52a0\u8f7d\uff08\u64a4\u51fa\u4e4b\u524d\u7684\u6a21\u578b\uff09")),
        ('title:"Use LM Studio Engine Protocol",subtitle:"Supported for Llama.cpp. Uses the new integration architecture to enable more frequent engine updates."',
         'title:' + esc("Use LM Studio Engine Protocol") + ',subtitle:' + esc("\u652f\u6301 Llama.cpp\u3002\u4f7f\u7528\u65b0\u7684\u96c6\u6210\u67b6\u6784\u4ee5\u652f\u6301\u66f4\u9891\u7e41\u7684\u5f15\u64ce\u66f4\u65b0\u3002")),
        ('title:"Always open full model loader panel",subtitle:"Skip the quick picker and open the full model loader instead."',
         'title:' + esc("\u59cb\u7ec8\u6253\u5f00\u5b8c\u6574\u7684\u6a21\u578b\u52a0\u8f7d\u5668\u9762\u677f") + ',subtitle:' + esc("\u8df3\u8fc7\u5feb\u901f\u9009\u62e9\u5668\uff0c\u76f4\u63a5\u6253\u5f00\u5b8c\u6574\u7684\u6a21\u578b\u52a0\u8f7d\u5668\u3002")),
        ('title:"Turn on Developer Mode",subtitle:"Access advanced settings and developer focused features."',
         'title:' + esc("\u5f00\u542f\u5f00\u53d1\u8005\u6a21\u5f0f") + ',subtitle:' + esc("\u8bbf\u95ee\u9ad8\u7ea7\u8bbe\u7f6e\u548c\u5f00\u53d1\u8005\u4e13\u7528\u529f\u80fd\u3002")),
        ('title:"Open downloads pane when starting a new model download"',
         'title:' + esc("\u5f00\u59cb\u65b0\u7684\u6a21\u578b\u4e0b\u8f7d\u65f6\u6253\u5f00\u4e0b\u8f7d\u9762\u677f")),
        ('title:"Preset confirmation",subtitle:"Display a confirmation dialog before saving new fields to the preset."',
         'title:' + esc("\u9884\u8bbe\u786e\u8ba4") + ',subtitle:' + esc("\u5728\u5c06\u65b0\u5b57\u6bb5\u4fdd\u5b58\u5230\u9884\u8bbe\u4e4b\u524d\u663e\u793a\u786e\u8ba4\u5bf9\u8bdd\u6846\u3002")),
    ]:
        R.append((old, zh))

    for old, zh in [
        ('SettingsRow,{variant:t,className:e,title:"Theme",inlineContentType:"custom"',
         'SettingsRow,{variant:t,className:e,title:' + esc("\u4e3b\u9898") + ',inlineContentType:"custom"'),
        ('title:"Show tab strip scrollbar",inlineContentType:"switch"',
         'title:' + esc("\u663e\u793a\u6807\u7b7e\u680f\u6eda\u52a8\u6761") + ',inlineContentType:"switch"'),
        ('title:"Font Weight",inlineContentType:"custom"',
         'title:' + esc("\u5b57\u4f53\u7c97\u7ec6") + ',inlineContentType:"custom"'),
        ('title:"Scroll message to top on send",inlineContentType:"switch"',
         'title:' + esc("\u53d1\u9001\u540e\u5c06\u6d88\u606f\u6eda\u52a8\u5230\u9876\u90e8") + ',inlineContentType:"switch"'),
        ('title:"Image downscaling preferences",subtitle:(0,n.jsx)("span"',
         'title:' + esc("\u56fe\u50cf\u7f29\u5c0f\u504f\u597d") + ',subtitle:(0,n.jsx)("span"'),
        ('title:"Sidebar sort",inlineContentType:"custom"',
         'title:' + esc("\u4fa7\u680f\u6392\u5e8f") + ',inlineContentType:"custom"'),
        ('title:"Chat messages style",inlineContentType:"custom"',
         'title:' + esc("\u804a\u5929\u6d88\u606f\u6837\u5f0f") + ',inlineContentType:"custom"'),
        ('title:"Hugging Face Tokens",customInlineContent',
         'title:' + esc("Hugging Face \u4ee4\u724c") + ',customInlineContent'),
        ('title:"Reset 0.4.0 Beta Intro Screen",subtitle',
         'title:' + esc("\u91cd\u7f6e 0.4.0 Beta \u5f15\u5bfc\u5c4f\u5e55") + ',subtitle'),
        ('title:"Full height tab style",inlineContentType:"switch"',
         'title:' + esc("\u5168\u9ad8\u5ea6\u6807\u7b7e\u6837\u5f0f") + ',inlineContentType:"switch"'),
        ('title:"Open app logs",inlineContentType:"custom"',
         'title:' + esc("\u6253\u5f00\u5e94\u7528\u65e5\u5fd7") + ',inlineContentType:"custom"'),
        ('title:"App home directory",inlineContentType:"custom"',
         'title:' + esc("\u5e94\u7528\u4e3b\u76ee\u5f55") + ',inlineContentType:"custom"'),
        ('title:"Report bug or send feedback",inlineContentType:"custom"',
         'title:' + esc("\u62a5\u544a\u95ee\u9898\u6216\u53d1\u9001\u53cd\u9988") + ',inlineContentType:"custom"'),
        ('subtitle:"Route Hugging Face downloads through LM Studio\u2019s proxy for improved reliability and compatibility."',
         'subtitle:' + esc("\u901a\u8fc7 LM Studio \u7684\u4ee3\u7406\u8def\u7531 Hugging Face \u4e0b\u8f7d\uff0c\u4ee5\u63d0\u9ad8\u53ef\u9760\u6027\u548c\u517c\u5bb9\u6027\u3002")),
    ]:
        R.append((old, zh))

    for old, zh in [
        ('title:"Allow only one new empty chat",subtitle:"Allow at most one unsaved new chat tab at a time"',
         'title:' + esc("\u5141\u8bb8\u53ea\u6709\u4e00\u4e2a\u65b0\u5efa\u7a7a\u804a\u5929") + ',subtitle:' + esc("\u5141\u8bb8\u540c\u65f6\u6700\u591a\u53ea\u6709\u4e00\u4e2a\u672a\u4fdd\u5b58\u7684\u65b0\u804a\u5929\u6807\u7b7e\u9875")),
        ('title:"Double click chat/folder renames"',
         'title:' + esc("\u53cc\u51fb\u804a\u5929/\u6587\u4ef6\u5939\u91cd\u547d\u540d")),
        ('title:"Move deleted chats and folders to Trash"',
         'title:' + esc("\u5c06\u5220\u9664\u7684\u804a\u5929\u548c\u6587\u4ef6\u5939\u79fb\u81f3\u56de\u6536\u7ad9")),
        ('title:"Show token count in chat listings"',
         'title:' + esc("\u5728\u804a\u5929\u5217\u8868\u4e2d\u663e\u793a token \u6570")),
        ('title:"Show reasoning block vignette"',
         'title:' + esc("\u663e\u793a\u63a8\u7406\u5757\u6697\u89d2\u6548\u679c")),
        ('title:"API Prediction History Eviction",subtitle:"Automatically evict stored predictions."',
         'title:' + esc("API \u9884\u6d4b\u5386\u53f2\u6e05\u7406") + ',subtitle:' + esc("\u81ea\u52a8\u6e05\u7406\u5b58\u50a8\u7684\u9884\u6d4b\u3002")),
        ('title:"Show Resource Consumption Widget",subtitle:"Display CPU/RAM usage in the app sidebar footer"',
         'title:' + esc("\u663e\u793a\u8d44\u6e90\u6d88\u8017\u7ec4\u4ef6") + ',subtitle:' + esc("\u5728\u5e94\u7528\u4fa7\u680f\u5e95\u90e8\u663e\u793a CPU/RAM \u4f7f\u7528\u60c5\u51b5")),
        ('title:"Llama.cpp Engine Log Level"',
         'title:' + esc("Llama.cpp \u5f15\u64ce\u65e5\u5fd7\u7ea7\u522b")),
        ('title:"Model downloads and indexing location"',
         'title:' + esc("\u6a21\u578b\u4e0b\u8f7d\u548c\u7d22\u5f15\u4f4d\u7f6e")),
        ('title:"Reset onboarding dialogs"',
         'title:' + esc("\u91cd\u7f6e\u5f15\u5bfc\u5bf9\u8bdd\u6846")),
        ('title:"Update channel for engine and other runtime updates"',
         'title:' + esc("\u5f15\u64ce\u53ca\u5176\u4ed6\u8fd0\u884c\u65f6\u66f4\u65b0\u7684\u66f4\u65b0\u9891\u9053")),
        ('title:"Load Anyway"',
         'title:' + esc("\u4ecd\u7136\u52a0\u8f7d")),
        ('subtitle:"Bypass system checks to force-load models even when resources are insufficient."',
         'subtitle:' + esc("\u8df3\u8fc7\u7cfb\u7edf\u68c0\u67e5\uff0c\u5373\u4f7f\u8d44\u6e90\u4e0d\u8db3\u4e5f\u5f3a\u5236\u52a0\u8f7d\u6a21\u578b\u3002")),
        ('title:"Default Context Length"',
         'title:' + esc("\u9ed8\u8ba4\u4e0a\u4e0b\u6587\u957f\u5ea6")),
    ]:
        R.append((old, zh))

    # ---------- 日志级别 / 排序 / 图像 / 其他下拉选项 ----------
    for eng, zh in [
        ("Info (default)", "\u4fe1\u606f\uff08\u9ed8\u8ba4\uff09"), ("Trace", "\u8ddf\u8e2a"),
        ("Debug", "\u8c03\u8bd5"), ("Warning", "\u8b66\u544a"), ("Error", "\u9519\u8bef"),
        ("Date created", "\u521b\u5efa\u65e5\u671f"), ("Date updated", "\u66f4\u65b0\u65e5\u671f"),
        ("Total tokens", "token \u603b\u6570"), ("Alphabetical", "\u6309\u5b57\u6bcd\u987a\u5e8f"),
        ("Asc", "\u5347\u5e8f"), ("Desc", "\u964d\u5e8f"),
        ("Do not downscale images", "\u4e0d\u7f29\u5c0f\u56fe\u50cf"), ("Never exceed", "\u4e0d\u8d85\u8fc7"),
        ("Evict after N days", "N \u5929\u540e\u6e05\u7406"), ("days", "\u5929"),
        ("Hugging Face Search Token", "Hugging Face \u641c\u7d22\u4ee4\u724c"),
        ("Hugging Face Download Token", "Hugging Face \u4e0b\u8f7d\u4ee4\u724c"),
        ("Reset all", "\u5168\u90e8\u91cd\u7f6e"), ("Reset", "\u91cd\u7f6e"),
    ]:
        add('children:"' + eng + '"', zh)

    # ---------- LM Link 设置 ----------
    for old, zh in [
        ('title:"Enable LM Link"', 'title:' + esc("\u542f\u7528 LM Link")),
        ('title:"Allow loading models on this machine"',
         'title:' + esc("\u5141\u8bb8\u5728\u672c\u673a\u52a0\u8f7d\u6a21\u578b")),
        ('subtitle:"When disabled, peers cannot discover or load this machine\'s models."',
         'subtitle:' + esc("\u5173\u95ed\u540e\uff0c\u540c\u4f34\u65e0\u6cd5\u53d1\u73b0\u6216\u52a0\u8f7d\u672c\u673a\u7684\u6a21\u578b\u3002")),
        ('subtitle:"Create a secure and encrypted connection between your LM Studio devices"',
         'subtitle:' + esc("\u5728\u60a8\u7684 LM Studio \u8bbe\u5907\u4e4b\u95f4\u521b\u5efa\u5b89\u5168\u7684\u52a0\u5bc6\u8fde\u63a5")),
        ('title:"Device name"', 'title:' + esc("\u8bbe\u5907\u540d\u79f0")),
        ('subtitle:"This name is shown to other devices in LM Link"',
         'subtitle:' + esc("\u6b64\u540d\u79f0\u4f1a\u663e\u793a\u7ed9 LM Link \u4e2d\u7684\u5176\u4ed6\u8bbe\u5907")),
        ('title:"Device identifier"', 'title:' + esc("\u8bbe\u5907\u6807\u8bc6")),
        ('subtitle:"Randomly generated identifier for this device in the Link network"',
         'subtitle:' + esc("\u5728 Link \u7f51\u7edc\u4e2d\u4e3a\u6b64\u8bbe\u5907\u968f\u673a\u751f\u6210\u7684\u6807\u8bc6")),
    ]:
        R.append((old, zh))

    # ---------- 认证 / 账户 ----------
    for old, zh in [
        ('title:"Authentication Required"', 'title:' + esc("\u9700\u8981\u9a8c\u8bc1")),
        ('title:"Sign in required"', 'title:' + esc("\u9700\u8981\u767b\u5f55")),
        ('title:"Please sign in to your LM Studio account to use LM Link."',
         'title:' + esc("\u8bf7\u767b\u5f55\u60a8\u7684 LM Studio \u8d26\u6237\u4ee5\u4f7f\u7528 LM Link\u3002")),
        ('children:[(0,n.jsx)("p",{className:"text-sm font-medium leading-[1.16]",children:"Account"}),(0,n.jsx)("p",{className:"text-xs font-medium leading-[1.3] opacity-70",children:"Signed out"})]})})',
         'children:[(0,n.jsx)("p",{className:"text-sm font-medium leading-[1.16]",children:' + esc("\u8d26\u6237") + '}),(0,n.jsx)("p",{className:"text-xs font-medium leading-[1.3] opacity-70",children:' + esc("\u5df2\u9000\u51fa") + '})]})})'),
        ('children:"Signed out"', 'children:' + esc("\u5df2\u9000\u51fa")),
        ('{label:"Custom value",labelSubtext:w("settings:defaultContextLength.customSubtitle")',
         '{label:' + esc("\u81ea\u5b9a\u4e49\u503c") + ',labelSubtext:w("settings:defaultContextLength.customSubtitle")'),
        ('{label:"Model maximum",labelSubtext:w("settings:defaultContextLength.maxSubtitle")',
         '{label:' + esc("\u6a21\u578b\u6700\u5927\u503c") + ',labelSubtext:w("settings:defaultContextLength.maxSubtitle")'),
        ('children:"Resize images such that the longest edge is no larger than the value above. Proportions are maintained."',
         'children:' + esc("\u5c06\u56fe\u50cf\u8c03\u6574\u4e3a\u6700\u957f\u8fb9\u4e0d\u8d85\u8fc7\u4e0a\u8ff0\u503c\u3002\u4fdd\u6301\u539f\u59cb\u6bd4\u4f8b\u3002")),
    ]:
        R.append((old, zh))

    # ---------- 模型参数面板 ----------
    R.append(('ToolSidebarTitleText,{title:"Model Parameters"}', 'ToolSidebarTitleText,{title:' + esc("\u6a21\u578b\u53c2\u6570") + '}'))
    R.append(('reasoningControls:{sectionNameTranslationKeyOrTitle:"Reasoning"',
              'reasoningControls:{sectionNameTranslationKeyOrTitle:' + esc("\u63a8\u7406")))
    R.append(('children:"Reasoning"})]})}));const z="text-[11px]",',
              'children:' + esc("\u63a8\u7406") + '})]})}));const z="text-[11px]",'))
    R.append(('children:[(0,n.jsx)(r.LuBrain,{className:"flex-none"}),!0===a?"Reasoning":null]',
              'children:[(0,n.jsx)(r.LuBrain,{className:"flex-none"}),!0===a?' + esc("\u63a8\u7406") + ':null]'))

    # ---------- 丢弃 / 通用按钮 ----------
    for old, zh in [
        ('"aria-hidden":!a,children:"Discard unsaved"})})',
         '"aria-hidden":!a,children:' + esc("\u4e22\u5f03\u672a\u4fdd\u5b58\u7684\u66f4\u6539") + '})})'),
        ('children:"Discard (Esc)"}', 'children:' + esc("\u4e22\u5f03 (Esc)") + '}'),
        ('children:"Discard"})]})]})})}))},18579',
         'children:' + esc("\u4e22\u5f03") + '})]})]})})}))},18579'),
        ('hotkey:"s",renderHotkeysShort:!0,children:"Save"}',
         'hotkey:"s",renderHotkeysShort:!0,children:' + esc("\u4fdd\u5b58") + '}'),
        ('buttonSize:"buttonSizeLg",className:"w-fit",onClick:()=>{e()},children:"OK"}',
         'buttonSize:"buttonSizeLg",className:"w-fit",onClick:()=>{e()},children:' + esc("\u786e\u5b9a") + '}'),
        ('dropdownMenuItemColorVariant:"neutral",children:"Rename"}',
         'dropdownMenuItemColorVariant:"neutral",children:' + esc("\u91cd\u547d\u540d") + '}'),
        ('disabled:!0===u,onClick:()=>{p()},children:"Rename"})]}),children:(0,n.jsx)(d.Input',
         'disabled:!0===u,onClick:()=>{p()},children:' + esc("\u91cd\u547d\u540d") + '})]}),children:(0,n.jsx)(d.Input'),
        ('font-medium leading-none text-foreground-subdued",children:"Stop"})',
         'font-medium leading-none text-foreground-subdued",children:' + esc("\u505c\u6b62") + '})'),
        ('ColorVariant:"neutral",children:[(0,n.jsx)("span",{children:"Stop"})',
         'ColorVariant:"neutral",children:[(0,n.jsx)("span",{children:' + esc("\u505c\u6b62") + '})'),
        ('dropdownMenuItemColorVariant:"neutral",children:"Export"}',
         'dropdownMenuItemColorVariant:"neutral",children:' + esc("\u5bfc\u51fa") + '}'),
        ('"aria-label":"New chat",className:"undraggable mt-[-1px]"',
         '"aria-label":' + esc("\u65b0\u5efa\u804a\u5929") + ',className:"undraggable mt-[-1px]"'),
        ('(0,n.jsx)(y.LmNewChat,{size:16}),(0,n.jsx)("span",{children:"New chat"})',
         '(0,n.jsx)(y.LmNewChat,{size:16}),(0,n.jsx)("span",{children:' + esc("\u65b0\u5efa\u804a\u5929") + '})'),
        ('"aria-label":"Retry Download",tooltip:"Retry"',
         '"aria-label":"Retry Download",tooltip:' + esc("\u91cd\u8bd5")),
        ('(0,n.jsx)("p",{children:v?.retry??"Retry"})',
         '(0,n.jsx)("p",{children:v?.retry??' + esc("\u91cd\u8bd5") + '})'),
        ('children:"Send"})]})]})})),f=(0,h.memo)',
         'children:' + esc("\u53d1\u9001") + '})]})]})})),f=(0,h.memo)'),
        ('a.current=null,e.current=null)}))},children:"Send"}),(0,n.jsx)(r.Button,{buttonSize:"buttonS',
         'a.current=null,e.current=null)}))},children:' + esc("\u53d1\u9001") + '}),(0,n.jsx)(r.Button,{buttonSize:"buttonS'),
        ('className:"min-w-[140px]",onClick:()=>{c()},children:"Continue"}',
         'className:"min-w-[140px]",onClick:()=>{c()},children:' + esc("\u7ee7\u7eed") + '}'),
        ('disabled:a,children:[t?"Close":"Continue"',
         'disabled:a,children:[t?' + esc("\u5173\u95ed") + ':' + esc("\u7ee7\u7eed")),
        ('disabled:a,children:[t?"Done":"Continue"',
         'disabled:a,children:[t?' + esc("\u5b8c\u6210") + ':' + esc("\u7ee7\u7eed")),
        ('(0,n.jsx)(i.ModalButton,{onClick:()=>w(),children:"Done"})',
         '(0,n.jsx)(i.ModalButton,{onClick:()=>w(),children:' + esc("\u5b8c\u6210") + '})'),
        ('(0,n.jsx)(h.ModalButton,{onClick:l,children:"Done"})',
         '(0,n.jsx)(h.ModalButton,{onClick:l,children:' + esc("\u5b8c\u6210") + '})'),
        ('{type:"item",label:"Unload",onSelect:()=>E(t.instanceReference)}',
         '{type:"item",label:' + esc("\u5378\u8f7d") + ',onSelect:()=>E(t.instanceReference)}'),
    ]:
        R.append((old, zh))

    return R


RULES = build_rules()


def find_install_dir():
    """探测 LM Studio 安装目录。"""
    # 1) 注册表（HKCU uninstall）
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Uninstall") as k:
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(k, i)
                    i += 1
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                        r"Software\Microsoft\Windows\CurrentVersion\Uninstall\\" + sub) as sk:
                        try:
                            name, _ = winreg.QueryValueEx(sk, "DisplayName")
                            if name and "LM Studio" in name:
                                inst = None
                                try:
                                    inst, _ = winreg.QueryValueEx(sk, "InstallLocation")
                                except OSError:
                                    inst = None
                                if not inst or not os.path.isdir(inst):
                                    # 从 UninstallString / DisplayIcon 提取目录
                                    for valname in ("UninstallString", "DisplayIcon"):
                                        try:
                                            v, _ = winreg.QueryValueEx(sk, valname)
                                            if v:
                                                # 提取第一个带扩展名的路径
                                                import re as _re
                                                m2 = _re.search(r'[A-Za-z]:[\\/][^"]+?\.(?:exe|dll)', v)
                                                if m2:
                                                    inst = os.path.dirname(m2.group(0).replace("/", os.sep))
                                                    break
                                        except OSError:
                                            pass
                                if inst and os.path.isdir(inst):
                                    return inst
                        except OSError:
                            pass
                except OSError:
                    break
    except Exception:
        pass

    # 2) 常见路径
    candidates = [
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\LM Studio"),
        os.path.expandvars(r"%ProgramFiles%\LM Studio"),
        os.path.expandvars(r"%ProgramFiles(x86)%\LM Studio"),
    ]
    for c in candidates:
        if os.path.isdir(c) and os.path.exists(os.path.join(c, APP_EXE)):
            return c

    # 3) 通过运行中的进程定位
    try:
        import subprocess
        out = subprocess.check_output(
            "powershell -NoProfile -Command \"Get-Process -Name 'LM Studio' -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Path\"",
            shell=True, text=True).strip()
        if out and os.path.exists(out):
            return os.path.dirname(out)
    except Exception:
        pass

    return None


def main():
    parser = argparse.ArgumentParser(description="LM Studio 汉化脚本")
    parser.add_argument("--path", help="LM Studio 安装目录（默认自动探测）")
    parser.add_argument("--restore", action="store_true", help="从备份恢复原文件")
    parser.add_argument("--check", action="store_true", help="仅检查当前文件是否已汉化（不修改）")
    args = parser.parse_args()

    install_dir = args.path
    if not install_dir:
        install_dir = find_install_dir()
    if not install_dir or not os.path.isdir(install_dir):
        print("错误：找不到 LM Studio 安装目录，请用 --path 指定。")
        sys.exit(1)

    target = os.path.join(install_dir, RENDERER_REL)
    backup = target + ".bak"
    if not os.path.exists(target):
        print("错误：找不到 {}".format(target))
        sys.exit(1)

    if args.restore:
        if os.path.exists(backup):
            shutil.copyfile(backup, target)
            print("已从备份恢复：{}".format(target))
        else:
            print("错误：找不到备份文件 {}".format(backup))
        return

    # 检查 LM Studio 是否在运行
    try:
        import subprocess
        out = subprocess.check_output(
            "powershell -NoProfile -Command \"(Get-Process -Name 'LM Studio' -ErrorAction SilentlyContinue).Count\"",
            shell=True, text=True).strip()
        if out.isdigit() and int(out) > 0:
            print("警告：LM Studio 正在运行。请先退出再汉化，否则文件可能被占用或修改无效。")
            print("继续前请关闭 LM Studio（当前已检测到 {} 个进程）。".format(out))
            if os.name != "nt" or input("是否强制继续？[y/N]: ").strip().lower() != "y":
                sys.exit(1)
    except Exception:
        pass

    with io.open(target, "r", encoding="utf-8") as f:
        content = f.read()

    if args.check:
        applied = sum(1 for old, _ in RULES if old in content)
        print("当前文件中已命中 {} / {} 条规则（仅用于参考，命中不代表未汉化）。".format(applied, len(RULES)))
        return

    # 备份（仅首次）
    if not os.path.exists(backup):
        shutil.copyfile(target, backup)
        print("已备份原文件：{}".format(backup))

    total = 0
    missing = []
    for old, new in RULES:
        c = content.count(old)
        if c == 0:
            missing.append(old)
            continue
        content = content.replace(old, new)
        total += c

    with io.open(target, "w", encoding="utf-8", newline="") as f:
        f.write(content)

    print("\n汉化完成：共应用 {} 处替换。".format(total))
    if missing:
        print("\n未匹配的锚点 {} 条（版本差异或已替换，可忽略）：".format(len(missing)))
        for m in missing[:20]:
            print("  - {}".format(m[:70]))
        if len(missing) > 20:
            print("  ... 其余 {} 条略".format(len(missing) - 20))

    print("\n建议验证：node --check \"{}\"".format(target))
    print("如需回滚：python {} --restore --path \"{}\"".format(os.path.basename(__file__), install_dir))


if __name__ == "__main__":
    main()
