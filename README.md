# AI-Document-Summary-Platform

## 项目简介

AI-Document-Summary-Platform 是一个支持文档上传并自动生成 AI 摘要的平台。用户可以上传 PDF 等文档，由后端 AI 模块自动提取内容并生成摘要，适合需要快速了解长文档核心内容的场景。

## 技术栈

后端采用 Django + Django REST 风格接口，划分 accounts、ai、documents、payments 等应用模块；前端采用 Vue3 + Vue Router + Pinia + Element Plus，通过 axios 调用后端接口，并使用 marked 渲染摘要内容。

## 主要功能

支持文档上传（含 PDF 解析）、AI 自动摘要生成、用户账号管理，并预留了支付模块用于后续商业化扩展。

## 测试

仓库中包含 test_api.py 及 create_test_pdf.py，用于生成测试用 PDF 文件并验证接口行为。
