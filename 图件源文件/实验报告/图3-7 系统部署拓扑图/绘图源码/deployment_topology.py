"""Draw project deployment roles and their UML communication paths."""

INK = '#213852'
MUTED = '#4B617B'
ACCENT = '#255993'
RULE = '#B6C8DB'
PATH = '#5B7690'
RUNTIME = '#EAF2FA'
ZONE = '#F3F7FB'
WHITE = '#FFFFFF'


def artifact(c, bounds, title, subtitle):
    x, y, right, bottom = bounds
    center = (x + right) // 2
    c.rect(bounds, fill=WHITE, outline=RULE, width=1, radius=5)
    c.text(f'«artifact» {title}', (center, y+23), size=21, fill=INK,
           bold=True, anchor='mm', max_width=right-x-14)
    c.text(subtitle, (center, bottom-20), size=19, fill=MUTED,
           anchor='mm', max_width=right-x-14)


def paths(c):
    c.rect((29, 552, 1297, 816), fill=ZONE, outline=RULE, width=1, radius=10)
    for title, x, right in (
        ('访问端', 29, 255),
        ('集中部署平台', 376, 942),
        ('学校既有系统', 1066, 1297),
    ):
        c.text(title, (x+5, 36), size=25, fill=ACCENT, bold=True, anchor='lm')
        c.path([(x, 58), (right, 58)], fill=RULE, width=1)

    # The endpoints are deployment nodes. All paths are solid and undirected.
    for line in (
        [(254, 257), (376, 257)],
        [(942, 197), (1066, 197)],
        [(942, 384), (1066, 384)],
        [(496, 464), (496, 516), (233, 516), (233, 621)],
        [(652, 464), (652, 621)],
        [(802, 464), (802, 516), (1078, 516), (1078, 621)],
    ):
        c.path(line, fill=PATH, width=2)

    for value, x, y, size, bold in (
        ('HTTPS', 316, 235, 25, True),
        ('页面与接口', 319, 279, 19, False),
        ('校级 SSO', 1004, 177, 22, True),
        ('加密通道', 1004, 218, 20, False),
        ('接口同步', 1004, 365, 22, True),
        ('按校启用', 1004, 405, 20, False),
        ('MySQL 内网连接', 364, 495, 23, False),
        ('配对备份／恢复核对', 942, 494, 22, False),
    ):
        c.text(value, (x, y), size=size, fill=INK, bold=bold, anchor='mm')
    c.text('受控附件读写', (669, 570), size=22, fill=INK, anchor='lm')
    c.text('数据与运维', (51, 577), size=24, fill=ACCENT, bold=True, anchor='lm')


def browser_node(c):
    c.device((29, 176, 254, 352), background='#F9FBFE', depth=12)
    c.text('«device»', (142, 199), size=19, fill=MUTED, anchor='mm')
    c.text('用户电脑', (142, 234), size=28, fill=INK, bold=True, anchor='mm')
    c.rect((44, 261, 239, 331), fill=RUNTIME, outline=RULE, width=1, radius=5)
    c.text('«executionEnvironment»', (142, 278), size=16, fill=MUTED, anchor='mm', max_width=185)
    c.text('电脑浏览器', (142, 308), size=24, fill=INK, bold=True, anchor='mm')

    c.rect((29, 379, 254, 464), fill=ZONE, outline=RULE, width=1, radius=7)
    c.text('基础文件交换', (142, 402), size=22, fill=ACCENT, bold=True, anchor='mm')
    c.text('学校管理员经浏览器', (142, 427), size=19, fill=MUTED, anchor='mm')
    c.text('上传名单／下载结果', (142, 449), size=19, fill=MUTED, anchor='mm')


def application_node(c):
    c.device((376, 86, 928, 464), background='#F9FBFE', depth=14)
    c.text('«device»', (397, 113), size=19, fill=MUTED, anchor='lm')
    c.text('平台应用服务器', (397, 144), size=30, fill=INK, bold=True, anchor='lm')
    c.text('Linux 或 Windows Server', (905, 144), size=20, fill=MUTED, anchor='rm')

    artifact(c, (397, 172, 642, 242), 'Web 静态资源', 'Vue 3／TypeScript')
    artifact(c, (654, 172, 908, 242), '分校接入配置', '认证与数据映射')

    c.rect((397, 255, 908, 447), fill=RUNTIME, outline=RULE, width=1, radius=7)
    c.text('«executionEnvironment»', (414, 278), size=18, fill=MUTED, anchor='lm')
    c.text('Java 21 / Spring Boot 3', (414, 308), size=28, fill=INK, bold=True, anchor='lm')
    c.rect((410, 329, 895, 433), fill=WHITE, outline=RULE, width=1, radius=5)
    c.text('«artifact» 平台应用（M-01～M-09）', (652, 353), size=24,
           fill=INK, bold=True, anchor='mm')
    c.path([(422, 371), (883, 371)], fill=RULE, width=1)
    for x in (570, 734):
        c.path([(x, 382), (x, 423)], fill=RULE, width=1)
    for x, code, name in (
        (490, 'M-01', '身份与校级接入'),
        (652, 'M-02～M-08', '实习业务'),
        (814, 'M-09', '公共支撑与运维'),
    ):
        c.text(code, (x, 389), size=18, fill=ACCENT, bold=True, anchor='mm')
        c.text(name, (x, 415), size=20, fill=INK, anchor='mm')


def school_nodes(c):
    c.device((1066, 140, 1286, 255), background='#F9FBFE', depth=11)
    c.text('«node»', (1176, 161), size=18, fill=MUTED, anchor='mm')
    c.text('学校统一身份认证', (1176, 197), size=25, fill=INK, bold=True,
           anchor='mm', max_width=201)
    c.text('校方验证／结果回传', (1176, 231), size=19, fill=MUTED, anchor='mm')

    c.device((1066, 321, 1286, 450), background='#F9FBFE', depth=11)
    c.text('«node»', (1176, 341), size=18, fill=MUTED, anchor='mm')
    c.text('教务／研究生', (1176, 372), size=25, fill=INK, bold=True, anchor='mm')
    c.text('培养管理系统', (1176, 402), size=25, fill=INK, bold=True, anchor='mm')
    c.text('名单与已发布结果', (1176, 430), size=19, fill=MUTED, anchor='mm')


def resource_nodes(c):
    c.device((53, 621, 412, 800), background='#F9FBFE', depth=12)
    c.text('«device» 数据库结点', (233, 648), size=25, fill=INK, bold=True, anchor='mm')
    c.rect((69, 672, 396, 784), fill=RUNTIME, outline=RULE, width=1, radius=6)
    c.text('«executionEnvironment»', (233, 691), size=17, fill=MUTED, anchor='mm')
    c.text('MySQL 8 / InnoDB', (233, 720), size=24, fill=INK, bold=True, anchor='mm')
    c.rect((82, 740, 383, 772), fill=WHITE, outline=RULE, width=1, radius=4)
    c.text('«artifact» 业务库与 audit_log', (233, 756), size=19, fill=INK,
           anchor='mm', max_width=283)

    c.device((479, 621, 824, 800), background='#F9FBFE', depth=12)
    c.text('«device» 附件存储结点', (652, 648), size=25, fill=INK, bold=True, anchor='mm')
    artifact(c, (495, 681, 808, 773), '受控业务附件', '按所属业务记录授权')

    c.device((889, 621, 1267, 800), background='#F9FBFE', depth=12)
    c.text('«device» 备份存储结点', (1078, 648), size=25, fill=INK, bold=True, anchor='mm')
    artifact(c, (906, 681, 1250, 773), '数据库与附件备份', '同一备份点及配对清单')

    c.text('结点表示运行职责。部署实例数、端口和资源规格按运行方案确认。',
           (661, 838), size=20, fill=MUTED, anchor='mm')


def draw_deployment(canvas):
    paths(canvas)
    browser_node(canvas)
    application_node(canvas)
    school_nodes(canvas)
    resource_nodes(canvas)
