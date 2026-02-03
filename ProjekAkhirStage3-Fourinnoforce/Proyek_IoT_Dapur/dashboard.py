import streamlit as st
import pandas as pd
import time
import os
import plotly.graph_objects as go
import paho.mqtt.client as mqtt

# mqtt
MQTT_BROKER = "broker.hivemq.com"
TOPIC_OUTPUT = "proyek_fourinnoforce/dapur/output"

# Initialize MQTT client 
mqtt_connected = False

def on_mqtt_connect(client, userdata, flags, rc):
    global mqtt_connected
    if rc == 0:
        mqtt_connected = True
    else:
        mqtt_connected = False

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_mqtt_connect

try:
    mqtt_client.connect(MQTT_BROKER, 1883, 60)
    mqtt_client.loop_start()
    time.sleep(1) 
except Exception as e:
    mqtt_connected = False

#halaman 
st.set_page_config(
    page_title="Kitchen Guard AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

FILE_CSV = "log_data_iot.csv"

# css
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp { 
        background: #FFFFFF;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: #1F3A5F;
    }
    
    [data-testid="stSidebar"] .css-1d391kg, [data-testid="stSidebar"] p, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }
    
    /* Main Title */
    h1 {
        color: #1F3A5F !important;
        font-weight: 700 !important;
        border-bottom: 4px solid #42C8D9;
        padding-bottom: 15px;
    }
    
    h2, h3, h4, h5 {
        color: #1F3A5F !important;
        font-weight: 600 !important;
    }
    
    /* Status Cards */
    .status-card {
        padding: 30px;
        border-radius: 10px;
        margin: 25px 0;
        box-shadow: 0 4px 12px rgba(31, 58, 95, 0.15);
        text-align: center;
        font-size: 28px;
        font-weight: 700;
    }
    
    .status-aman { 
        background: linear-gradient(135deg, #42C8D9 0%, #5DD9E8 100%);
        color: #1F3A5F;
        border: 3px solid #42C8D9;
    }
    
    .status-bahaya { 
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8787 100%);
        color: #FFFFFF;
        border: 3px solid #FF6B6B;
        animation: gentle-pulse 2s ease-in-out infinite;
    }
    
    @keyframes gentle-pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.85; }
    }
    
    /* Buttons */
    .stButton > button {
        background: #42C8D9;
        color: #1F3A5F;
        border: none;
        border-radius: 8px;
        padding: 12px 28px;
        font-weight: 700;
        font-size: 15px;
        transition: all 0.3s ease;
        border: 2px solid #42C8D9;
    }
    
    .stButton > button:hover {
        background: #1F3A5F;
        color: #FFFFFF;
        border: 2px solid #42C8D9;
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(66, 200, 217, 0.4);
    }
    
    /* Info Box in Sidebar */
    .info-box {
        background: rgba(66, 200, 217, 0.15);
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
        border-left: 4px solid #42C8D9;
        color: #FFFFFF;
        font-size: 14px;
    }
    
    /* Expander */
    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border-radius: 8px;
        border: 2px solid #42C8D9;
        box-shadow: 0 2px 8px rgba(66, 200, 217, 0.1);
    }
    
    /* Metrics */
    div[data-testid="stMetricValue"] {
        color: #1F3A5F;
        font-size: 26px;
        font-weight: 700;
    }
    
    div[data-testid="stMetricLabel"] {
        color: #1F3A5F;
        font-weight: 600;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #F8F9FA;
        color: #1F3A5F;
        border-radius: 8px 8px 0 0;
        padding: 12px 24px;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #42C8D9;
        color: #1F3A5F;
    }
    
    /* Info/Success/Error Messages */
    .stAlert {
        border-radius: 8px;
    }
    
    /* Update Info Bar */
    .update-bar {
        background: #F8F9FA;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #42C8D9;
        margin: 10px 0;
        color: #1F3A5F;
        font-weight: 500;
    }
    </style>
""", unsafe_allow_html=True)

# gauge function
def create_gauge(value, title, max_val, color_ranges):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = value,
        title = {'text': title, 'font': {'size': 22, 'family': 'Inter', 'color': '#1F3A5F', 'weight': 600}},
        number = {'font': {'size': 36, 'family': 'Inter', 'color': '#1F3A5F', 'weight': 700}},
        gauge = {
            'axis': {'range': [None, max_val], 'tickwidth': 2, 'tickcolor': '#1F3A5F'},
            'bar': {'color': "#42C8D9", 'thickness': 0.7},
            'bgcolor': "white",
            'borderwidth': 3,
            'bordercolor': "#1F3A5F",
            'steps': color_ranges,
            'threshold': {
                'line': {'color': "#FF6B6B", 'width': 5},
                'thickness': 0.8,
                'value': value
            }
        }
    ))
    fig.update_layout(
        height=280, 
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='white',
        plot_bgcolor='white',
        font={'family': 'Inter', 'color': '#1F3A5F'}
    )
    return fig

def send_buzzer_off():
    """Send MQTT command to turn off buzzer"""
    try:
        if not mqtt_connected:
            mqtt_client.reconnect()
            time.sleep(0.5)
        
        result = mqtt_client.publish(TOPIC_OUTPUT, "AMAN", qos=1)
        
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            return True
        else:
            return False
    except Exception as e:
        return False

# sidebar
with st.sidebar:
    st.markdown("<div style='text-align: center; padding: 20px 0;'>", unsafe_allow_html=True)
    st.image("https://cdn-icons-png.flaticon.com/512/2395/2395469.png", width=100)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("# Kitchen Guard")
    st.markdown("### AI Safety Monitor")
    
    st.markdown("---")
    
    st.markdown("### System Status")
    st.markdown('<div class="info-box">MQTT Connected<br>Real-time Active<br>AI Detection ON</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### Controls")
    if st.button("Turn Off Buzzer", key="buzzer_off", use_container_width=True):
        if send_buzzer_off():
            st.success("Buzzer turned OFF")
        else:
            st.error("Failed to send command")
    
    st.markdown("---")
    
    st.markdown("### Information")
    st.markdown('<div class="info-box">Ensure device is connected to WiFi for optimal monitoring</div>', unsafe_allow_html=True)

# bgn utama
st.title("Kitchen Guard Dashboard")
st.markdown("Real-Time Kitchen Safety Monitoring System")

placeholder = st.empty()

while True:
    with placeholder.container():
        if os.path.exists(FILE_CSV):
            try:
                df = pd.read_csv(FILE_CSV)
                if not df.empty:
                    last = df.iloc[-1]
                    status_ai = last['status_ai']
                    waktu = last['timestamp']
                    uid = time.time()

                    # status bannernya
                    if status_ai == "BAHAYA":
                        st.markdown('<div class="status-card status-bahaya">DANGER: GAS LEAK DETECTED</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-aman">SAFE - All Systems Normal</div>', unsafe_allow_html=True)

                    # last update informationnya
                    st.markdown(f'<div class="update-bar"><strong>Last Update:</strong> {waktu} | <strong>AI Status:</strong> {status_ai}</div>', unsafe_allow_html=True)

                    st.markdown("---")

                    # current readings
                    st.subheader("Current Sensor Readings")
                    k1, k2, k3 = st.columns(3)
                    
                    with k1:
                        fig_suhu = create_gauge(last['temperature'], "Temperature (°C)", 100, [
                            {'range': [0, 35], 'color': "#E8F6F8"},
                            {'range': [35, 45], 'color': "#FFE8B3"},
                            {'range': [45, 100], 'color': "#FFD1D1"}
                        ])
                        st.plotly_chart(fig_suhu, use_container_width=True, key=f"gauge_suhu_{uid}")
                    
                    with k2:
                        fig_gas = create_gauge(last['gas_level'], "Gas Level (PPM)", 5000, [
                            {'range': [0, 1000], 'color': "#E8F6F8"},
                            {'range': [1000, 2000], 'color': "#FFE8B3"},
                            {'range': [2000, 5000], 'color': "#FFD1D1"}
                        ])
                        st.plotly_chart(fig_gas, use_container_width=True, key=f"gauge_gas_{uid}")
                    
                    with k3:
                        fig_humid = create_gauge(last['humidity'], "Humidity (%)", 100, [
                            {'range': [0, 40], 'color': "#FFD1D1"},
                            {'range': [40, 70], 'color': "#E8F6F8"},
                            {'range': [70, 100], 'color': "#C5E8F0"}
                        ])
                        st.plotly_chart(fig_humid, use_container_width=True, key=f"gauge_humid_{uid}")

                    st.markdown("---")

                    # rangkuman statistik
                    with st.expander("Statistical Summary", expanded=False):
                        st.markdown("##### Data Statistics (All Records)")
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.markdown("**Temperature**")
                            st.metric("Minimum", f"{df['temperature'].min():.1f}°C")
                            st.metric("Maximum", f"{df['temperature'].max():.1f}°C")
                            st.metric("Average", f"{df['temperature'].mean():.1f}°C")
                        
                        with col2:
                            st.markdown("**Humidity**")
                            st.metric("Minimum", f"{df['humidity'].min():.1f}%")
                            st.metric("Maximum", f"{df['humidity'].max():.1f}%")
                            st.metric("Average", f"{df['humidity'].mean():.1f}%")
                        
                        with col3:
                            st.markdown("**Gas Level**")
                            st.metric("Minimum", f"{df['gas_level'].min()} ppm")
                            st.metric("Maximum", f"{df['gas_level'].max()} ppm")
                            st.metric("Average", f"{df['gas_level'].mean():.0f} ppm")

                    # histori
                    danger_count = (df['status_ai'] == "BAHAYA").sum()
                    if danger_count > 0:
                        with st.expander(f"Alert History ({danger_count} alerts)", expanded=False):
                            alert_df = df[df['status_ai'] == "BAHAYA"][['timestamp','temperature','humidity','gas_level','status_ai']].tail(20)
                            st.markdown("##### Recent Danger Alerts (Last 20)")
                            st.dataframe(
                                alert_df.rename(columns={
                                    'timestamp':'Time',
                                    'temperature':'Temperature (°C)',
                                    'humidity':'Humidity (%)',
                                    'gas_level':'Gas (ppm)',
                                    'status_ai':'Status'
                                }),
                                use_container_width=True,
                                hide_index=True
                            )

                    st.markdown("---")

                    # charts
                    st.subheader("Historical Trends (Last 100 Readings)")
                    tab1, tab2, tab3 = st.tabs(["Gas Levels", "Temperature", "Humidity"])
                    
                    with tab1:
                        fig_gas_trend = go.Figure()
                        fig_gas_trend.add_trace(go.Scatter(
                            x=df['timestamp'].tail(100), 
                            y=df['gas_level'].tail(100), 
                            mode='lines',
                            line=dict(color='#FF6B6B', width=2.5),
                            fill='tozeroy',
                            fillcolor='rgba(255, 107, 107, 0.15)',
                            name='Gas Level'
                        ))
                        fig_gas_trend.update_layout(
                            height=340,
                            margin=dict(l=30, r=30, t=30, b=30),
                            xaxis_title='Time',
                            yaxis_title='Gas (ppm)',
                            font={'family': 'Inter', 'color': '#1F3A5F', 'size': 12},
                            hovermode='x unified',
                            plot_bgcolor='white',
                            paper_bgcolor='white',
                            xaxis=dict(showgrid=True, gridcolor='#E8F6F8', gridwidth=1),
                            yaxis=dict(showgrid=True, gridcolor='#E8F6F8', gridwidth=1)
                        )
                        st.plotly_chart(fig_gas_trend, use_container_width=True, key=f"trend_gas_{uid}")
                    
                    with tab2:
                        fig_temp_trend = go.Figure()
                        fig_temp_trend.add_trace(go.Scatter(
                            x=df['timestamp'].tail(100), 
                            y=df['temperature'].tail(100), 
                            mode='lines',
                            line=dict(color='#1F3A5F', width=2.5),
                            fill='tozeroy',
                            fillcolor='rgba(31, 58, 95, 0.15)',
                            name='Temperature'
                        ))
                        fig_temp_trend.update_layout(
                            height=340,
                            margin=dict(l=30, r=30, t=30, b=30),
                            xaxis_title='Time',
                            yaxis_title='Temperature (°C)',
                            font={'family': 'Inter', 'color': '#1F3A5F', 'size': 12},
                            hovermode='x unified',
                            plot_bgcolor='white',
                            paper_bgcolor='white',
                            xaxis=dict(showgrid=True, gridcolor='#E8F6F8', gridwidth=1),
                            yaxis=dict(showgrid=True, gridcolor='#E8F6F8', gridwidth=1)
                        )
                        st.plotly_chart(fig_temp_trend, use_container_width=True, key=f"trend_temp_{uid}")
                    
                    with tab3:
                        fig_humid_trend = go.Figure()
                        fig_humid_trend.add_trace(go.Scatter(
                            x=df['timestamp'].tail(100), 
                            y=df['humidity'].tail(100), 
                            mode='lines',
                            line=dict(color='#42C8D9', width=2.5),
                            fill='tozeroy',
                            fillcolor='rgba(66, 200, 217, 0.15)',
                            name='Humidity'
                        ))
                        fig_humid_trend.update_layout(
                            height=340,
                            margin=dict(l=30, r=30, t=30, b=30),
                            xaxis_title='Time',
                            yaxis_title='Humidity (%)',
                            font={'family': 'Inter', 'color': '#1F3A5F', 'size': 12},
                            hovermode='x unified',
                            plot_bgcolor='white',
                            paper_bgcolor='white',
                            xaxis=dict(showgrid=True, gridcolor='#E8F6F8', gridwidth=1),
                            yaxis=dict(showgrid=True, gridcolor='#E8F6F8', gridwidth=1)
                        )
                        st.plotly_chart(fig_humid_trend, use_container_width=True, key=f"trend_humid_{uid}")

            except Exception as e:
                st.error(f"Error reading data: {e}")
        else:
            st.info("Waiting for data... Please ensure the backend is running.")
        
        time.sleep(1)