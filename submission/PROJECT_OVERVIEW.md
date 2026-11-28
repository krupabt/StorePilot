# StorePilot — Project Overview

## Problem Statement
Small business owners want to launch online stores quickly without learning complex e-commerce dashboards or paying high SaaS and AI subscription fees.

## Solution
**StorePilot** ("Your store. Your business. Managed with Claude.") is a SaaS commerce platform where merchants manage their stores, products, inventory, orders, and analytics externally through **Claude** via the **Model Context Protocol (MCP)**—while StorePilot handles persistent PostgreSQL storage, business rules, tenant isolation, and an independent public storefront.

## Target Customers
- Small retail & D2C business owners
- Solo creators and local brands
- Merchants who already use Claude and want conversational store management

## Core Principles
1. **Zero Embedded AI**: StorePilot makes zero OpenAI, Anthropic, or Gemini API calls. Claude runs externally via MCP, keeping platform AI inference costs at ₹0.
2. **Independent Storefront**: Customers browse, search, add to cart, and place Cash on Delivery (COD) orders 24/7 even when Claude is disconnected.
3. **Single Source of Truth**: Both the Merchant Dashboard REST API and the MCP Server call the exact same business service layer (`app/services/services.py`) and database.
