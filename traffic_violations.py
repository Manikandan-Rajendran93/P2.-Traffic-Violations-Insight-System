import streamlit as st
from sqlalchemy import create_engine
import pandas as pd
import plotly.express as px

engine = create_engine('mysql+mysqlconnector://root:9095@localhost/traffic')

def fetch_data(query, params = None):
    print("!! CONNECTING WITH DATABAE !!")
    df = pd.read_sql(query, engine, params = params)
    return df

@st.cache_data
def get_data(query, params = None):
    return fetch_data(query, params)

st.set_page_config(
    page_title = "Traffic Violations Insights",
    page_icon = "🚦"
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)        
local_css("style.css")        

st.markdown('<p class="main-header">🚦 TRAFFIC VIOLATIONS INSIGHTS</p>', unsafe_allow_html=True)

tab_kpi, tab_filters, tab_charts, tab_data = st.tabs(
    ["INSIGHT MATRIX", "ANALYZE BY FILTERS", "INTERACTIVE INSIGHTS", "ANALYTICAL VIEWS"]
    )

# 1.KPIs
with tab_kpi:
    st.markdown('<p class="custom-subheader">📊 INSIGHT MATRIX</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html = True)
    df_kpis = get_data("""select 
        (select (count(distinct case when fatal = 1 then seqid end) * 100.0 / count(distinct seqid)) 
        from traffic_insights) as fatal_rate, 
        (select (count(distinct case when alcohol = 1 then seqid end) * 100.0 / count(distinct seqid)) 
        from traffic_insights) as alcohol_rate, 
        (select (count(distinct case when accident = 1 then seqid end) * 100.0 / count(distinct seqid)) 
        from traffic_insights) as accident_rate,
        (select (count(distinct seqid)) from traffic_insights) as no_of_traffic_stops""")

    [fatality_rate, total_drink_and_drive, rate_of_accident, total_traffic_stops] = df_kpis.iloc[0]

    kpi_columns = st.columns(4)
    kpi_columns[0].metric(label = "FATALITIE RATE", value = f'{round(fatality_rate, 2)} %')
    kpi_columns[1].metric(label = "DRINK AND DRIVE RATE", value = f'{round(total_drink_and_drive, 2)} %')
    kpi_columns[2].metric(label = "RATE OF ACCIDENT", value = f'{round(rate_of_accident, 2)} %')
    kpi_columns[3].metric(label = "TOTAL NO OF TRAFFIC STOPS", value = f'{int(total_traffic_stops)} Nos.')
    
    st.divider()

    df_kpis = get_data("""select
        (select 
        (count(distinct case when belts = 0 
        and vehicle_code not in ('01', '19', '28', '29', '30', '27', '09', '25') 
        then seqid end) * 100.0 / 
        count(distinct case when vehicle_code not in('01', '19', '28', '29', '30', '27', '09', '25') then seqid end)) 
        from traffic_insights) as belt_non_compliance_rate,
        (select (count(distinct case when personal_injury = 1 then seqid end) * 100.0 / count(distinct seqid)) 
        from traffic_insights) as accident_rate,
        (select (count(distinct case when property_damage = 1 then seqid end) * 100.0 / count(distinct seqid)) 
        from traffic_insights) as accident_rate,
        (select (count(distinct description)) from traffic_insights) as no_of_violations""")

    [rate_of_seatbelt_non_compliance, rate_of_injury, rate_of_property_damage, unique_violations] = df_kpis.iloc[0]

    kpi_columns = st.columns(4)
    kpi_columns[0].metric(label = "RATE OF SEATBELT NON-COMPLIANCE", value = f'{round(rate_of_seatbelt_non_compliance, 2)} %')
    kpi_columns[1].metric(label = "RATE OF PERSONAL INJURY", value = f'{round(rate_of_injury, 2)} %')
    kpi_columns[2].metric(label = "RATE OF PROPERTY DAMAGE", value = f'{round(rate_of_property_damage, 2)} %')
    kpi_columns[3].metric(label = "UNIQUE NO OF VIOLATIONS", value = f'{int(unique_violations)} Nos.')

# 2.FILTERS
with tab_filters:
    location_df = get_data("select distinct location from traffic_insights")["location"].tolist()
    vehicle_category_df = get_data("select distinct vehicle_category from traffic_insights")["vehicle_category"].tolist()
    gender_df = get_data("select distinct gender from traffic_insights")["gender"].tolist()
    race_df = get_data("select distinct race from traffic_insights")["race"].tolist()
    violation_category_df = get_data("select distinct description from traffic_insights")["description"].tolist()
    dates_df = get_data("""
        select distinct date(timestamp_of_stop) 
        as stop_date from traffic_insights 
        order by stop_date desc""")["stop_date"].tolist()
    sorted_dates = sorted(dates_df)

    if "status_key" not in st.session_state:
        st.session_state.status_key = "ALL"

    def clear_filters():
        st.session_state["location_key"] = "ALL"
        st.session_state["vehicle_key"] = "ALL"
        st.session_state["gender_key"] = "ALL"
        st.session_state["race_key"] = "ALL"
        st.session_state["description_key"] = "ALL"
        st.session_state["date_key"] = "ALL"   

    st.markdown('<p class="custom-subheader">🔍 DEEP-DIVE VIOLATION ANALYSIS</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html = True)
    with st.expander("FILTER OPTIONS", expanded = True):
        filter_col1, filter_col2, filter_col3 = st.columns(3)
        filter_col4, filter_col5, filter_col6 = st.columns(3)
        with filter_col1:
            location = st.selectbox("Location", ["ALL"] + location_df, key = "location_key")
        with filter_col2:
            vehicle = st.selectbox("Vehicle_Category", ["ALL"] + vehicle_category_df, key = "vehicle_key")
        with filter_col3:
            gender = st.selectbox("Gender", ["ALL"] + gender_df, key = "gender_key")
        with filter_col4:
            race = st.selectbox("Race", ["ALL"] + race_df, key = "race_key")
        with filter_col5:
            violation = st.selectbox("Violation_Type", ["ALL"] + violation_category_df, key = "description_key")
        with filter_col6:
            date = st.selectbox("Date", ["ALL"] + sorted_dates, key = "date_key")

        st.button("🧹 Reset All Filters", on_click = clear_filters, type = "secondary") 

    query = "select * from traffic_insights where 1=1"

    if location != "ALL":
        query += f" and location = '{location}'"

    if vehicle != "ALL":
        query += f" and vehicle_category = '{vehicle}'"

    if gender != "ALL":
        query += f" and gender = '{gender}'"

    if race != "ALL":
        query += f" and race = '{race}'"

    if violation != "ALL":
        query += f" and description = '{violation}'"

    if date != "ALL":
        query += f" and date(timestamp_of_stop) = '{date}'"    

    final_query = query + f" LIMIT 1000"           

    filtered_df = get_data(final_query)
    st.dataframe(filtered_df, width = "stretch")

    column_d1, = st.columns(1)
    with column_d1:
        csv = filtered_df.to_csv(index = False).encode("utf-8")    
        st.download_button("📥 Export Filtered Results", data=csv, file_name="traffic_violations_log.csv", mime="text/csv")    

# 3.VISUALS
with tab_charts:
    st.markdown('<p class="custom-subheader">📈 INTERACTIVE INSIGHTS</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html = True)

    chart_column1, chart_column2, chart_column3 = st.columns(3)
    
    with chart_column1:
        day_df = get_data(
        """select 
        date_format(timestamp_of_stop, '%W') as day_of_week, 
        count(*) as no_of_occasions,
        dayofweek(timestamp_of_stop) as day_index -- added for correct sorting
        from traffic_insights 
        group by day_of_week, day_index
        order by day_index asc"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS BY DAY</p>', unsafe_allow_html=True)
        fig_day = px.bar(
            day_df, x = "day_of_week", y = "no_of_occasions",
            labels = {"day_of_week": "DAYS", "no_of_occasions": "FREQUENCY"},
            )
        st.plotly_chart(fig_day)
    
    with chart_column2:
        month_df = get_data(
        """select 
        date_format(timestamp_of_stop, '%M') as month_name, 
        count(*) as no_of_occasions,
        month(timestamp_of_stop) as month_index
        from traffic_insights 
        group by month_name, month_index
        order by month_index asc"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS BY MONTH</p>', unsafe_allow_html=True)
        fig_month = px.bar(
            month_df, x = "month_name", y = "no_of_occasions",
            labels = {"month_name": "MONTHS", "no_of_occasions": "FREQUENCY"},
            )
        fig_month.update_xaxes(tickangle = 35)
        st.plotly_chart(fig_month)
    
    with chart_column3:
        timestamp_df = get_data(
        """select 
        date_format(timestamp_of_stop, '%H:00') as hour_block, 
        count(*) as no_of_occasions 
        from traffic_insights 
        group by hour_block 
        order by hour_block asc"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS BY TIMEZONE</p>', unsafe_allow_html=True)
        fig_time = px.line(
            timestamp_df, x = "hour_block", y = "no_of_occasions",
            labels = {"hour_block": "TIMEZONE", "no_of_occasions": "FREQUENCY"},
            markers = True
            )
        fig_time.update_xaxes(tickangle = 35)
        st.plotly_chart(fig_time)

    st.divider()        

    chart_column1, chart_column2 = st.columns(2)  
    
    with chart_column1:
        gender_df = get_data(
        """select gender, 
        count(*) as gender_counts 
        from traffic_insights 
        group by gender
        order by gender_counts desc"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS RATE BY GENDER</p>', unsafe_allow_html=True)
        fig_gender = px.pie(gender_df, names = "gender", values = "gender_counts")
        fig_gender.update_traces(textposition = "inside", textinfo = "percent+label")
        st.plotly_chart(fig_gender)
        

    with chart_column2:
        search_race_df = get_data("""select race, 
        sum(search_conducted) as total_search, 
        count(*) as total_stops, 
        round((sum(search_conducted) / count(*)) * 100, 2) as search_rate_percentage 
        from traffic_insights group by race
        order by search_rate_percentage desc""")
        st.markdown('<p class="custom-text">POLICE SEARCH CONDUCTED RATE BY RACE</p>', unsafe_allow_html=True)
        fig_race = px.pie(search_race_df, names = "race", values = "search_rate_percentage")
        fig_race.update_traces(textposition = "inside", textinfo = "percent+label")
        st.plotly_chart(fig_race)       
    
    st.divider()

    chart_column1, chart_column2, chart_column3 = st.columns(3)
    
    with chart_column1:
        vehicle_df = get_data("""select 
        vehicle_category, 
        count(vehicle_category) as number_of_times from traffic_insights 
        group by vehicle_category 
        order by number_of_times desc 
        limit 7;""")
        st.markdown('<p class="custom-text">VEHICLE CATEGORY VS VIOLATIONS</p>', unsafe_allow_html=True)
        fig_vehicle = px.bar(
            vehicle_df, x = "vehicle_category", y = "number_of_times",
            labels = {"vehicle_category": "VEHICLE CATEGORY", "number_of_times": "FREQUENCY"},
            )
        st.plotly_chart(fig_vehicle)        

    with chart_column2:
        make_df = get_data(
        """select make, 
        count(*) as no_of_citations 
        from traffic_insights
        group by make 
        order by no_of_citations 
        desc limit 10"""
        )
        st.markdown('<p class="custom-text">MAKE VS VIOLATIONS</p>', unsafe_allow_html=True)
        fig_make = px.bar(
            make_df, x = "make", y = "no_of_citations",
            labels = {"make": "MAKE", "no_of_citations": "NO OF CITATIONS"},
            )
        st.plotly_chart(fig_make)         

    with chart_column3:
        hazmat_df = get_data(
        """select vehicle_category, 
        count(distinct seqid) as hazmat_stops
        from traffic_insights 
        where hazmat = 1 
        group by vehicle_category
        order by hazmat_stops desc;"""
        )
        st.markdown('<p class="custom-text">VEHICLE CATEGORY WITH HAZARDOUS MATERIALS VIOLATIONS</p>', unsafe_allow_html=True)
        fig_hazmat = px.bar(
            hazmat_df, x = "vehicle_category", y = "hazmat_stops",
            labels = {"vehicle_category": "VEHICLE CATEGORY", "hazmat_stops": "INSTANCES"},
            )
        st.plotly_chart(fig_hazmat)
    
    st.divider()

    chart_column, = st.columns(1)
 
    with chart_column:
        map_df = get_data(
        """SELECT 
        ROUND(latitude, 3) as latitude, 
        ROUND(longitude, 3) as longitude, 
        COUNT(*) as violation_count
        FROM traffic_insights 
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        GROUP BY latitude, longitude
        order by violation_count desc
        limit 10000;"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS DENSITY</p>', unsafe_allow_html=True)
        fig_map = px.density_mapbox(
        map_df, lat='latitude', lon='longitude', 
        z='violation_count',radius=15, center=dict(lat=39.15, lon=-77.2), 
        zoom=9, mapbox_style="carto-darkmatter",color_continuous_scale="Hot"
        )
        fig_map.update_layout(
        template="plotly_dark",
        margin={"r":0,"t":0,"l":0,"b":0},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_map)
      
# 4.ANALYTICAL VIEWS        
with tab_data: 
    st.markdown('<p class="custom-subheader">📊 ANALYTICAL VIEWS</p>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html = True)
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "MOSE REPEATED VIOLATIONS", 
        "LOCATION WITH MORE VIOLATIONS", 
        "CORRELATION BETWEEN LOCATION AND VIOLATIONS",
        "VIOLATIONS LEAD TO MORE ACCIDENTS",
        "VIOLATIONS LEAD TO MORE FATALITIES"
        ])
    
    with tab1:
        df = get_data(
            """select description as most_repeated_violation, 
            count(description) as number_of_repetitions from traffic_insights 
            group by description 
            order by number_of_repetitions desc LIMIT 25"""
        )
        st.markdown('<p class="custom-text">MOSE REPEATED VIOLATIONS</p>', unsafe_allow_html=True)
        st.dataframe(df, width = "stretch")    

    with tab2:
        df = get_data(
            """select location, 
            count(location) as number_of_violations 
            from traffic_insights 
            group by location 
            order by number_of_violations
            desc limit 25"""
        )
        st.markdown('<p class="custom-text">LOCATIONS WITH HIGH VIOLATIONS FREQUENCY</p>', unsafe_allow_html=True)
        st.dataframe(df, width = "stretch")

    with tab3:
        df = get_data(
        """select location, description, 
        count(*) as no_of_occurrence 
        from traffic_insights 
        group by description, location 
        order by no_of_occurrence 
        desc limit 50"""
        ) 
        st.markdown('<p class="custom-text">CORRELATION BETWEEN LOCATION AND VIOLATIONS</p>', unsafe_allow_html=True)  
        st.write("")
        st.dataframe(df, width = "stretch")

    with tab4:
        df = get_data(
        """select description, 
        count(accident = 1) as no_of_accidents 
        from traffic_insights 
        where accident = 1 
        group by description 
        order by no_of_accidents desc"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS LEAD TO MORE ACCIDENTS</p>', unsafe_allow_html=True)   
        st.dataframe(df, width = "stretch")

    with tab5:
        df = get_data(
        """select description, 
        count(fatal = 1) as no_of_fatalities 
        from traffic_insights 
        where fatal = 1 
        group by description 
        order by no_of_fatalities desc"""
        )
        st.markdown('<p class="custom-text">VIOLATIONS LEAD TO MORE FATALITIES</p>', unsafe_allow_html=True)
        st.dataframe(df, width = "stretch")        

