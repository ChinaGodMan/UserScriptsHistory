import json
        star_temp += stats.get('installs', 0)
        star_installs.append(star_temp)
    output_dir = 'stats'
    os.makedirs(output_dir, exist_ok=True)

    # 绘制图像
    plt.style.use("cyberpunk")
    plt.figure(figsize=(20, 10), dpi=100)
    plt.rcParams['font.sans-serif'] = ['HYWenHei']  # 用来正常显示中文标签
    plt.title(script_name, fontdict={'size': 30})
    plt.xlabel("日期(Date)", fontdict={'size': 30})
    plt.ylabel("安装数 Installs(Greasy Fork)", fontdict={'size': 30})
    plt.xticks(fontsize=20)
    plt.yticks(fontsize=20)
    plt.plot(pd.to_datetime(star_date), star_installs, linewidth=4.0)
    output_path = os.path.join(output_dir, f'{greasyfork_id}.png')
    mplcyberpunk.make_lines_glow()  # 使线条发光
    mplcyberpunk.add_gradient_fill(alpha_gradientglow=0.5)  # 添加渐变填充
    plt.savefig(output_path)
    plt.close()


def main():
    # 人民的勤务员脚本列表
    url = 'https://github.com/ChinaGodMan/UserScripts/raw/main/docs/ScriptsPath.json'
    data = fetch_json_data(url)

    if not data:
        print("错误：无法获取脚本列表")
        return
    script_update_checks = {}
    script_update_checks["total"] = 0
    output_file = "daily_update_checks.json"
    current_date = datetime.now().strftime("%Y-%m-%d")
    for script in data.get('scripts', []):
        greasyfork_id = script.get('greasyfork_id')
        if not greasyfork_id:
            print("错误：脚本数据不完整")
            continue

        script_name = script.get('name', 'Unknown Script')
        is_sleazy = script.get('adult', False)

        # 获取脚本统计数据
        star_json = fetch_script_stats(greasyfork_id, is_sleazy)
        last_day = list(star_json.keys())[-1]

        # 最后日期不允许等于当天，🤓当天数据还要实时统计，不如始终获取前一天数据（新发布的除外，因为他只有当天的数据）
        
        if last_day == current_date and len(list(star_json.keys())) > 2:
            last_day = list(star_json.keys())[-2]
            
        daily_update_checks = star_json[last_day]["update_checks"]
        script_update_checks[greasyfork_id] = daily_update_checks
        script_update_checks["total"] +=daily_update_checks
        if not star_json:
            continue
        plot_script_stats(script_name, greasyfork_id, star_json)     
    script_update_checks["total_int"] =script_update_checks["total"]   
    script_update_checks = dict(sorted(script_update_checks.items(), key=lambda item: item[1], reverse=True))
    script_update_checks["total"] = format_total(script_update_checks["total"])
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(script_update_checks, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    main()
