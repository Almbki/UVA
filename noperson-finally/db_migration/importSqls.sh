
# 导入主 SQL 文件
mysql -u root -p123456 noperson < noperson.sql

# 依次导入增量更新脚本 (按文件名顺序)
mysql -u root -p123456 noperson < create_banner_table.sql
mysql -u root -p123456 noperson < create_device_activity_table.sql
mysql -u root -p123456 noperson < create_device_rental_table.sql
mysql -u root -p123456 noperson < create_farmer_favorite_address.sql
mysql -u root -p123456 noperson < create_feedback_table.sql
mysql -u root -p123456 noperson < create_message_table.sql
mysql -u root -p123456 noperson < create_payment_tables.sql
mysql -u root -p123456 noperson < create_system_config_table.sql
mysql -u root -p123456 noperson < create_transaction_record.sql
mysql -u root -p123456 noperson < add_flyer_complaint.sql
mysql -u root -p123456 noperson < add_flyer_evaluation.sql
mysql -u root -p123456 noperson < add_payment_fields.sql
mysql -u root -p123456 noperson < add_rental_status.sql
mysql -u root -p123456 noperson < alter_feedback_table.sql
mysql -u root -p123456 noperson < create_admin_table.sql
mysql -u root -p123456 noperson < update_amount_decimal.sql

# (可选) 导入测试数据
mysql -u root -p123456 noperson < test_data.sql
mysql -u root -p123456 noperson < test_demand_data.sql