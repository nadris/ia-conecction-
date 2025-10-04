import streamlit as st
import redis
import json
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import time

# Configuración de la página
st.set_page_config(
    page_title="Sistema de Detección de Fraude",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuración de Redis
REDIS_URL = "redis://redis:6379"

@st.cache_resource
def get_redis_connection():
    """Obtener conexión a Redis"""
    try:
        r = redis.from_url(REDIS_URL)
        r.ping()
        return r
    except Exception as e:
        st.error(f"Error conectando con Redis: {e}")
        return None

@st.cache_data(ttl=0)
def get_transactions_data():
    """Obtener datos de transacciones desde Redis"""
    r = get_redis_connection()
    if not r:
        return []
    
    try:
        transactions = r.lrange('transactions', 0, 1000)
        transaction_data = []
        
        for tx in transactions:
            try:
                tx_data = json.loads(tx)
                transaction_data.append(tx_data)
            except json.JSONDecodeError:
                continue
        
        return transaction_data
    except Exception as e:
        st.error(f"Error obteniendo transacciones: {e}")
        return []

@st.cache_data(ttl=30)
def get_statistics():
    """Obtener estadísticas del sistema"""
    r = get_redis_connection()
    if not r:
        return {}
    
    try:
        stats_str = r.get('dashboard_stats')
        if stats_str:
            return json.loads(stats_str)
        
        # Calcular estadísticas básicas si no están en Redis
        transactions = get_transactions_data()
        if not transactions:
            return {}
        
        total_transactions = len(transactions)
        fraud_transactions = sum(1 for tx in transactions if tx.get('prediction', {}).get('isFraud', False))
        fraud_rate = (fraud_transactions / total_transactions) * 100 if total_transactions > 0 else 0
        
        avg_amount = np.mean([tx.get('amount', 0) for tx in transactions])
        avg_confidence = np.mean([tx.get('prediction', {}).get('confidence', 0) for tx in transactions])
        
        return {
            'system_health': {
                'total_transactions': total_transactions,
                'fraud_transactions': fraud_transactions,
                'fraud_rate': round(fraud_rate, 2),
                'avg_amount': round(avg_amount, 2),
                'avg_confidence': round(avg_confidence, 2)
            },
            'last_updated': datetime.now().isoformat(),
            'status': 'healthy'
        }
    except Exception as e:
        st.error(f"Error obteniendo estadísticas: {e}")
        return {}

def get_model_info():
    """Obtener información del modelo"""
    r = get_redis_connection()
    if not r:
        return {}
    
    try:
        model_str = r.get('fraud_detection_model')
        if model_str:
            model_data = json.loads(model_str)
            return {
                'version': model_data.get('version', 'unknown'),
                'created_at': model_data.get('created_at', 'unknown'),
                'metrics': model_data.get('metrics', {}),
                'loaded': True
            }
        return {'loaded': False}
    except Exception as e:
        st.error(f"Error obteniendo información del modelo: {e}")
        return {'loaded': False}

def main():
    # Título principal
    st.title("🛡️ Sistema de Detección de Fraude en Tiempo Real")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("📊 Panel de Control")
        
        # Botón para actualizar datos
        if st.button("🔄 Actualizar Datos", type="primary"):
            st.cache_data.clear()
            st.rerun()
        
        # Auto-refresh automático cada 1 segundo
        st.markdown("---")
        st.markdown("**⚡ MÁXIMA VELOCIDAD**")
        st.markdown("*Actualizando cada 1 segundo*")
        st.markdown("🚀 **TIEMPO REAL**")
        
        # Información del sistema
        st.subheader("📊 Resumen del Sistema")
        transactions = get_transactions_data()
        if transactions:
            total_tx = len(transactions)
            fraud_tx = sum(1 for tx in transactions if tx.get('prediction', {}).get('isFraud', False))
            fraud_rate = (fraud_tx / total_tx * 100) if total_tx > 0 else 0
            
            st.metric("Total Transacciones", total_tx)
            st.metric("Fraudes Detectados", fraud_tx)
            st.metric("Tasa de Fraude", f"{fraud_rate:.1f}%")
        else:
            st.info("No hay transacciones disponibles")
    
    # Métricas principales
    st.header("📈 Métricas Principales")
    
    transactions = get_transactions_data()
    if transactions:
        # Calcular métricas directamente
        total_transactions = len(transactions)
        fraud_transactions = sum(1 for tx in transactions if tx.get('prediction', {}).get('isFraud', False))
        fraud_rate = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
        
        # Calcular montos y confianza - asegurar que sean numéricos
        amounts = []
        for tx in transactions:
            amount = tx.get('amount', 0)
            if amount is not None:
                try:
                    amounts.append(float(amount))
                except (ValueError, TypeError):
                    continue
        
        confidences = []
        for tx in transactions:
            confidence = tx.get('prediction', {}).get('confidence', 0)
            if confidence is not None:
                try:
                    confidences.append(float(confidence))
                except (ValueError, TypeError):
                    continue
        
        avg_amount = np.mean(amounts) if amounts else 0
        avg_confidence = np.mean(confidences) if confidences else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Transacciones",
                value=total_transactions,
                delta=None
            )
        
        with col2:
            st.metric(
                label="Tasa de Fraude",
                value=f"{fraud_rate:.2f}%",
                delta=None
            )
        
        with col3:
            st.metric(
                label="Monto Promedio",
                value=f"${avg_amount:,.2f}",
                delta=None
            )
        
        with col4:
            st.metric(
                label="Confianza Promedio",
                value=f"{avg_confidence:.2f}",
                delta=None
            )
    else:
        st.warning("No hay datos disponibles")
    
    # Gráficos
    st.header("📊 Análisis de Transacciones")
    
    transactions = get_transactions_data()
    
    if transactions:
        # Convertir a DataFrame
        df = pd.DataFrame(transactions)
        
        # Preparar datos para gráficos
        df['timestamp'] = pd.to_datetime(df.get('timestamp', df.get('createdAt', datetime.now().isoformat())))
        df['is_fraud'] = df['prediction'].apply(lambda x: x.get('isFraud', False) if isinstance(x, dict) else False)
        df['confidence'] = df['prediction'].apply(lambda x: x.get('confidence', 0) if isinstance(x, dict) else 0)
        
        # Asegurar que amount sea numérico
        df['amount'] = pd.to_numeric(df.get('amount', 0), errors='coerce').fillna(0)
        
        # Gráfico de torta prominente
        st.subheader("🥧 Distribución de Fraudes vs Transacciones Válidas")
        
        # Calcular estadísticas para la torta
        total_transactions = len(df)
        fraud_transactions = df['is_fraud'].sum()
        valid_transactions = total_transactions - fraud_transactions
        fraud_percentage = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
        valid_percentage = (valid_transactions / total_transactions * 100) if total_transactions > 0 else 0
        
        # Crear gráfico de torta mejorado
        fig_pie = go.Figure(data=[go.Pie(
            labels=['✅ Transacciones Válidas', '🚨 Transacciones Fraudulentas'],
            values=[valid_transactions, fraud_transactions],
            hole=0.4,  # Hacer un donut
            marker_colors=['#28a745', '#dc3545'],
            textinfo='label+percent+value',
            textfont_size=14,
            hovertemplate='<b>%{label}</b><br>Cantidad: %{value}<br>Porcentaje: %{percent}<extra></extra>'
        )])
        
        fig_pie.update_layout(
            title={
                'text': f"Distribución Total: {total_transactions} Transacciones<br><sub>Válidas: {valid_transactions} ({valid_percentage:.1f}%) | Fraudes: {fraud_transactions} ({fraud_percentage:.1f}%)</sub>",
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 16}
            },
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),
            height=500
        )
        
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Métricas destacadas debajo de la torta
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="📊 Total Transacciones",
                value=total_transactions,
                delta=None
            )
        
        with col2:
            st.metric(
                label="✅ Transacciones Válidas",
                value=valid_transactions,
                delta=f"{valid_percentage:.1f}%"
            )
        
        with col3:
            st.metric(
                label="🚨 Transacciones Fraudulentas",
                value=fraud_transactions,
                delta=f"{fraud_percentage:.1f}%"
            )
        
        with col4:
            st.metric(
                label="📈 Tasa de Fraude",
                value=f"{fraud_percentage:.1f}%",
                delta=None
            )
        
        # Gráficos adicionales
        st.subheader("📈 Análisis Adicional")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💰 Monto vs Confianza")
            fig_scatter = px.scatter(
                df,
                x='amount',
                y='confidence',
                color='is_fraud',
                title="Relación entre Monto y Confianza",
                color_discrete_map={False: '#28a745', True: '#dc3545'},
                labels={'amount': 'Monto ($)', 'confidence': 'Confianza (%)'},
                hover_data=['name', 'age', 'transactionType']
            )
            fig_scatter.update_layout(height=400)
            st.plotly_chart(fig_scatter, use_container_width=True)
        
        with col2:
            st.subheader("📊 Distribución por Tipo de Transacción")
            if 'transactionType' in df.columns:
                type_fraud = df.groupby('transactionType')['is_fraud'].agg(['count', 'sum']).reset_index()
                type_fraud['fraud_rate'] = (type_fraud['sum'] / type_fraud['count'] * 100).round(1)
                
                fig_bar = px.bar(
                    type_fraud,
                    x='transactionType',
                    y='fraud_rate',
                    title="Tasa de Fraude por Tipo",
                    color='fraud_rate',
                    color_continuous_scale='Reds',
                    labels={'fraud_rate': 'Tasa de Fraude (%)', 'transactionType': 'Tipo de Transacción'}
                )
                fig_bar.update_layout(height=400)
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No hay datos de tipo de transacción disponibles")
        
        # Gráfico temporal
        st.subheader("Tendencia Temporal")
        
        # Agrupar por hora
        df['hour'] = df['timestamp'].dt.hour
        hourly_stats = df.groupby('hour').agg({
            'is_fraud': ['count', 'sum'],
            'amount': 'mean',
            'confidence': 'mean'
        }).round(2)
        
        hourly_stats.columns = ['total_transactions', 'fraud_transactions', 'avg_amount', 'avg_confidence']
        hourly_stats['fraud_rate'] = (hourly_stats['fraud_transactions'] / hourly_stats['total_transactions'] * 100).round(2)
        
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=hourly_stats.index,
            y=hourly_stats['fraud_rate'],
            mode='lines+markers',
            name='Tasa de Fraude (%)',
            line=dict(color='#DC143C')
        ))
        fig_line.add_trace(go.Scatter(
            x=hourly_stats.index,
            y=hourly_stats['total_transactions'],
            mode='lines+markers',
            name='Total Transacciones',
            yaxis='y2',
            line=dict(color='#2E8B57')
        ))
        
        fig_line.update_layout(
            title="Tendencia por Hora",
            xaxis_title="Hora del Día",
            yaxis=dict(title="Tasa de Fraude (%)", side="left"),
            yaxis2=dict(title="Total Transacciones", side="right", overlaying="y"),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_line, use_container_width=True)
        
        # Tabla detallada de transacciones
        st.subheader("📋 Detalle de Transacciones")
        
        # Preparar datos para la tabla con más información
        display_df = df.copy()
        
        # Agregar columnas calculadas
        display_df['fraud_status'] = display_df['is_fraud'].map({True: '🚨 Fraude', False: '✅ Válida'})
        display_df['confidence_pct'] = (display_df['confidence'] * 100).round(1)
        
        # Extraer información adicional de la transacción
        display_df['transaction_type'] = display_df.get('transactionType', 'N/A')
        display_df['location'] = display_df.get('location', 'N/A')
        display_df['gender'] = display_df.get('gender', 'N/A')
        
        # Seleccionar y renombrar columnas para mostrar
        columns_to_show = [
            'timestamp', 'name', 'age', 'gender', 'amount', 'income', 
            'transaction_type', 'location', 'fraud_status', 'confidence_pct'
        ]
        
        display_df = display_df[columns_to_show].copy()
        
        # Renombrar columnas para mejor presentación
        display_df = display_df.rename(columns={
            'timestamp': '📅 Fecha/Hora',
            'name': '👤 Nombre',
            'age': '🎂 Edad',
            'gender': '⚧ Género',
            'amount': '💰 Monto ($)',
            'income': '💼 Ingresos ($)',
            'transaction_type': '🏦 Tipo',
            'location': '🌍 Ubicación',
            'fraud_status': '🛡️ Estado',
            'confidence_pct': '📊 Confianza (%)'
        })
        
        # Formatear la fecha
        display_df['📅 Fecha/Hora'] = pd.to_datetime(display_df['📅 Fecha/Hora']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        # Ordenar por fecha más reciente
        display_df = display_df.sort_values('📅 Fecha/Hora', ascending=False)
        
        # Mostrar tabla con estilo
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=400
        )
        
        # Estadísticas adicionales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Transacciones Válidas", len(display_df[display_df['🛡️ Estado'] == '✅ Válida']))
        
        with col2:
            st.metric("Transacciones Fraudulentas", len(display_df[display_df['🛡️ Estado'] == '🚨 Fraude']))
        
        with col3:
            avg_conf = display_df['📊 Confianza (%)'].mean()
            st.metric("Confianza Promedio", f"{avg_conf:.1f}%")
        
        # Estadísticas por tipo de transacción
        if 'transactionType' in df.columns:
            st.subheader("Análisis por Tipo de Transacción")
            
            type_stats = df.groupby('transactionType').agg({
                'is_fraud': ['count', 'sum'],
                'amount': 'mean',
                'confidence': 'mean'
            }).round(2)
            
            type_stats.columns = ['total', 'fraud_count', 'avg_amount', 'avg_confidence']
            type_stats['fraud_rate'] = (type_stats['fraud_count'] / type_stats['total'] * 100).round(2)
            
            st.dataframe(type_stats, use_container_width=True)
    
    else:
        st.info("No hay transacciones disponibles para mostrar")
    
    # Auto-refresh manual más agresivo
    if st.button("🔄 REFRESCAR AHORA", type="primary", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    
    # Auto-refresh automático cada 1 segundo - MÁXIMA VELOCIDAD
    time.sleep(1)
    st.rerun()

if __name__ == "__main__":
    main()
