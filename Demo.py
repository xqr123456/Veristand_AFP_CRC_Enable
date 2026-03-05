# -----------------------
# 0、开发人：徐群人，联系方式：2314005802@qq.com
# 1、手动创建 CRC_Counter_EnableSwitch 文件夹、 多个 wait for distribution channel %d 且初始值给1 、Automatic Frame Processing
# 2、直接运行该程序，运行完后，veristand会提示替换文件，选“否”
# 3、最后运行时间 2026.3.5.21:32
# -----------------------


import re
from lxml import etree
import os
import shutil
from datetime import datetime



# =========================================================
# 方法：获取节点完整路径
# 从当前节点一直向上找到 Root，并拼接 Name 形成路径
# 例如：
# Channel → User Channels → Controller → Targets
# =========================================================
def get_channel_path(node):

    path = []

    while node is not None:

        name = node.get("Name")

        if name:
            path.append(name)

        node = node.getparent()

    path.reverse()

    return "/".join(path)


# =========================================================
# 读取 nivssdf 文件
# =========================================================
file = r"C:\Users\Administrator\Documents\VeriStand Projects\Default Project 4\Default Project 4.nivssdf"

tree = etree.parse(file)
root = tree.getroot()


# =========================================================
# Step1：查找所有 Automatic Frame Processing 节点
# =========================================================
afp_sections = root.xpath(".//Section[@Name='Automatic Frame Processing']")

if len(afp_sections) == 0:
    print("未找到 Automatic Frame Processing")
    exit()

print(f"找到 {len(afp_sections)} 个 Automatic Frame Processing")


# container1 保存 AFP 信息
container1 = []


# =========================================================
# 遍历每一个 Automatic Frame Processing
# =========================================================
for sec in afp_sections:

    identifier = sec.get("Identifier")

    # AFP 的父节点（通常是 Frame）
    parent = sec.getparent()

    parent_name = parent.get("Name")

    # 去掉 (数字) 例如：
    # Frame_0xC6 (198) → Frame_0xC6
    new_parent_name = re.sub(r"\s*\(\d+\)", "", parent_name)


    # 查找 CRC / Counter Section
    crc = sec.xpath("./Section[@Name='CRC']")
    counter = sec.xpath("./Section[@Name='Counter']")

    crc_id = crc[0].get("Identifier") if crc else None
    counter_id = counter[0].get("Identifier") if counter else None


    # 自动生成通道名称
    crc_name = f"CRC_{new_parent_name}"
    counter_name = f"Counter_{new_parent_name}"


    # 保存信息
    container1.append({
        "afp_identifier": identifier,
        "parent_name": parent_name,
        "crc_identifier": crc_id,
        "counter_identifier": counter_id,
        "crc_name": crc_name,
        "counter_name": counter_name,
        "crc_name_exists": 0,
        "counter_name_exists": 0,
    })

    for item in container1:
        print(item)


    # =====================================================
    # Step2：修改 CRC Section
    # =====================================================

    crc_section = sec.xpath("./Section[@Name='CRC']")[0]

    # 获取 user.CD.Data
    data_prop = crc_section.xpath("./Properties/Property[@Name='user.CD.Data']")

    if data_prop:

        prop = data_prop[0]

        # 判断是否已经是 U32Array
        u32array = prop.xpath("./U32Array")

        if not u32array:

            # 删除旧 U32
            u32 = prop.xpath("./U32")
            for node in u32:
                prop.remove(node)

            # 创建 U32Array
            array_node = etree.SubElement(prop, "U32Array")

            # 写入数组
            values = [0, 0, 0, 1]

            for v in values:
                elem = etree.SubElement(array_node, "Elem")
                elem.text = str(v)


    # 勾选 Enable
    crc_enable = crc_section.xpath(
        "./Properties/Property[@Name='user.CD.CRC Dep Ptr Enabled?']/Boolean"
    )

    if crc_enable:
        crc_enable[0].text = "true"


    # 生成 CRC 通道路径
    crc_channel_path = f"Targets/Controller/User Channels/CRC_Counter_EnableSwitch/{crc_name}"


    # 添加 CRC Dep Ptr
    dep_ptr = crc_section.xpath(
        "./Properties/Property[@Name='user.CD.CRC Dep Ptr']"
    )

    if not dep_ptr:

        properties_node = crc_section.xpath("./Properties")[0]

        prop = etree.SubElement(properties_node, "Property")
        prop.set("Name", "user.CD.CRC Dep Ptr")

        dep_node = etree.SubElement(prop, "DependentNode")
        dep_node.set("Path", crc_channel_path)


    # =====================================================
    # Step3：修改 Counter Section
    # =====================================================

    counter_section = sec.xpath("./Section[@Name='Counter']")[0]

    data_prop = counter_section.xpath("./Properties/Property[@Name='user.CD.Data']")

    if data_prop:

        prop = data_prop[0]

        u32array = prop.xpath("./U32Array")

        if not u32array:

            u32 = prop.xpath("./U32")

            for node in u32:
                prop.remove(node)

            array_node = etree.SubElement(prop, "U32Array")

            values = [0, 0, 0, 1]

            for v in values:
                elem = etree.SubElement(array_node, "Elem")
                elem.text = str(v)


    counter_enable = counter_section.xpath(
        "./Properties/Property[@Name='user.CD.CTR Dep Ptr Enabled?']/Boolean"
    )

    if counter_enable:
        counter_enable[0].text = "true"


    counter_channel_path = f"Targets/Controller/User Channels/CRC_Counter_EnableSwitch/{counter_name}"

    dep_ptr = counter_section.xpath(
        "./Properties/Property[@Name='user.CD.CTR Dep Ptr']"
    )

    if not dep_ptr:

        properties_node = counter_section.xpath("./Properties")[0]

        prop = etree.SubElement(properties_node, "Property")
        prop.set("Name", "user.CD.CTR Dep Ptr")

        dep_node = etree.SubElement(prop, "DependentNode")
        dep_node.set("Path", counter_channel_path)


# =========================================================
# Step4：查找 CRC_Counter_EnableSwitch
# =========================================================
EnableSwitch_node = root.xpath("//Section[@Name='CRC_Counter_EnableSwitch']")

if not EnableSwitch_node:
    print("未找到 CRC_Counter_EnableSwitch")

else:

    EnableSwitch_node = EnableSwitch_node[0]

    channels = EnableSwitch_node.xpath(".//Channel")

    channel_names = [ch.get("Name") for ch in channels]

    print("CRC_Counter_EnableSwitch 找到通道:", channel_names)


# =========================================================
# Step5：标记已经存在的通道
# =========================================================
for item in container1:

    counter_name = item["counter_name"]
    crc_name = item["crc_name"]

    if counter_name in channel_names:
        item["counter_name_exists"] = 1

    if crc_name in channel_names:
        item["crc_name_exists"] = 1


for item in container1:
    print(item)


# =========================================================
# Step6：查找所有 wait for distribution channel
# =========================================================
wait_channels = EnableSwitch_node.xpath(
    ".//Channel[starts-with(@Name,'wait for distribution channel')]"
)

print("找到 wait_channels 数量:", len(wait_channels))


# =========================================================
# Step7：生成需要替换的通道名称
# =========================================================
replace_names = []

for item in container1:

    if item["counter_name_exists"] == 0:
        replace_names.append(item["counter_name"])

    if item["crc_name_exists"] == 0:
        replace_names.append(item["crc_name"])


print(replace_names)


# =========================================================
# Step8：替换 wait channel 名称
# =========================================================
for ch, new_name in zip(wait_channels, replace_names):

    print("替换:", ch.get("Name"), "→", new_name)

    ch.set("Name", new_name)


# =========================================================
# Step9：重新获取 EnableSwitch 下所有通道
# 并计算通道路径
# =========================================================
New_EnableSwitch_node = root.xpath("//Section[@Name='CRC_Counter_EnableSwitch']")[0]

channels = New_EnableSwitch_node.xpath(".//Channel")

container2 = []

for ch in channels:

    channel_names = ch.get("Name")

    channel_identifier = ch.get("identifier")

    channel_path = get_channel_path(ch)

    # 删除最前面的 Project 名
    channel_path = channel_path.split("/", 1)[1]

    container2.append({
        "channel_names": channel_names,
        "channel_identifier": channel_identifier,
        "channel_path": channel_path,
    })


for item in container2:
    print(item)


# =========================================================
# Step10：保存 XML
# =========================================================
base, ext = os.path.splitext(file)
time_str = datetime.now().strftime("%Y%m%d_%H%M%S")

old_file = f"{base}_old_{time_str}{ext}"

# 先保存新工程到临时文件
temp_file = f"{base}_new{ext}"

tree.write(
    temp_file,
    encoding="utf-8",
    xml_declaration=True,
    pretty_print=False
)

# 备份旧工程
shutil.move(file, old_file)

# 替换新工程
shutil.move(temp_file, file)

print("原工程备份:", old_file)
print("新工程保存:", file)
print("修改完成")