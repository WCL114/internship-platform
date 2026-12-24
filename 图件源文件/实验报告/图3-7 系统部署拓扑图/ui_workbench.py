"""Render the UC-31 student confirmation screen for figure 3-6."""

WHITE = '#FFFFFF'
SURFACE = '#F8FAFD'
SIDEBAR = '#F1F5FA'
BORDER = '#D9E3EF'
INK = '#1B2F49'
MUTED = '#52667F'
PRIMARY = '#215BB0'
BLUE_SOFT = '#E5EFFD'
AMBER = '#854711'

ICONS = {
    'cap': (((-13,-3),(0,-9),(13,-3),(0,3),(-13,-3)), ((-7,1),(-7,7),(0,10),(7,7),(7,1))),
    'bell': (((-9,5),(-7,1),(-7,-4),(-4,-8),(4,-8),(7,-4),(7,1),(9,5),(-9,5)), ((-3,9),(3,9))),
    'grid': (((-9,-9),(-2,-9),(-2,-2),(-9,-2),(-9,-9)), ((2,-9),(9,-9),(9,-2),(2,-2),(2,-9)),
             ((-9,2),(-2,2),(-2,9),(-9,9),(-9,2)), ((2,2),(9,2),(9,9),(2,9),(2,2))),
    'briefcase': (((-11,-5),(11,-5),(11,9),(-11,9),(-11,-5)),
                  ((-5,-5),(-5,-10),(5,-10),(5,-5)), ((-11,1),(11,1))),
    'file': (((-8,-10),(3,-10),(8,-5),(8,10),(-8,10),(-8,-10)),
             ((3,-10),(3,-5),(8,-5)), ((-4,0),(4,0)), ((-4,5),(4,5))),
    'calendar': (((-10,-8),(10,-8),(10,10),(-10,10),(-10,-8)),
                 ((-10,-2),(10,-2)), ((-5,-11),(-5,-5)), ((5,-11),(5,-5)), ((-4,4),(0,7),(5,2))),
    'award': (((-7,-8),(7,-8),(9,-4),(7,4),(0,7),(-7,4),(-9,-4),(-7,-8)),
              ((-5,6),(-5,11),(0,8),(5,11),(5,6))),
    'arrow': (((-8,0),(7,0)), ((2,-5),(7,0),(2,5))),
    'chevron': (((-3,-5),(2,0),(-3,5)),),
    'down': (((-4,-2),(0,2),(4,-2)),),
    'building': (((-9,11),(-9,-10),(7,-10),(7,11)), ((-13,11),(13,11)),
                 ((-4,-5),(-1,-5)), ((2,-5),(4,-5)), ((-4,0),(-1,0)), ((2,0),(4,0)), ((-4,5),(4,5))),
    'check': (((-5,0),(-1,4),(6,-4)),),
    'clock': (((0,-6),(0,0),(5,3)),),
    'info': (((0,-4),(0,-3)), ((0,0),(0,6))),
}


def icon(c, name, center, color):
    x, y = center
    for segment in ICONS[name]:
        c.path([(x+dx, y+dy) for dx,dy in segment], fill=color, width=2)


def shell(c):
    c.rect((12, 16, 1308, 710), fill='#E5EBF3', outline=None, radius=18)
    c.rect((12, 11, 1308, 705), fill=SURFACE, outline=BORDER, width=1, radius=18)
    c.rect((13, 12, 1307, 83), fill=WHITE, outline=None, radius=17)
    c.rect((13, 36, 1307, 84), fill=WHITE, outline=None)
    c.path([(13, 84), (1306, 84)], fill=BORDER, width=1)

    c.rect((34, 28, 76, 68), fill=PRIMARY, outline=None, radius=11)
    icon(c, 'cap', (55, 48), WHITE)
    c.text('校企协同实习实践管理平台', (90, 49), size=27, bold=True, anchor='lm')
    icon(c, 'bell', (939, 49), MUTED)
    c.text('通知', (960, 48), size=22, fill=INK, anchor='lm')
    c.path([(1021, 33), (1021, 63)], fill=BORDER, width=1)
    c.rect((1040, 28, 1169, 68), fill=BLUE_SOFT, outline=None, radius=10)
    c.text('甲校 · 学生', (1104, 48), size=22, fill=PRIMARY, bold=True, anchor='mm')
    c.text('切换身份', (1187, 48), size=21, fill=INK, anchor='lm')
    icon(c, 'down', (1282, 49), MUTED)

    c.rect((13, 85, 193, 704), fill=SIDEBAR, outline=None, radius=16)
    c.rect((13, 85, 193, 108), fill=SIDEBAR, outline=None)
    c.rect((166, 85, 193, 704), fill=SIDEBAR, outline=None)
    c.path([(194, 85), (194, 704)], fill=BORDER, width=1)
    menu = (
        ('grid', '工作台', 129),
        ('briefcase', '实习项目', 186),
        ('file', '我的申请', 243),
        ('calendar', '我的安排', 300),
        ('award', '成绩与复核', 357),
    )
    for item, label, y in menu:
        active = item == 'file'
        color = PRIMARY if active else MUTED
        if active:
            c.rect((23, y-23, 183, y+23), fill='#DCEBFD', outline=None, radius=9)
        icon(c, item, (44, y), color)
        c.text(label, (64, y), size=22, fill=color, bold=active, anchor='lm')


def page_heading(c):
    c.text('我的申请', (219, 110), size=22, fill=PRIMARY, anchor='lm')
    icon(c, 'chevron', (322, 111), '#8195AE')
    c.text('预录用详情', (338, 110), size=22, fill=MUTED, anchor='lm')
    c.text('确认参加实习', (219, 158), size=39, fill=INK, bold=True, anchor='lm')
    c.rect((480, 139, 615, 177), fill=BLUE_SOFT, outline=None, radius=19)
    c.ellipse((495, 154, 503, 162), fill=PRIMARY)
    c.text('已预录用', (514, 158), size=22, fill=PRIMARY, bold=True, anchor='lm')
    c.rect((1168, 94, 1286, 126), fill='#EFF3F8', outline=BORDER, width=1, radius=16)
    c.text('示例数据', (1227, 110), size=20, fill=MUTED, anchor='mm')


def offer_details(c):
    c.rect((218, 337, 953, 529), outline=BORDER, width=1, radius=13)
    c.rect((242, 359, 297, 411), fill=BLUE_SOFT, outline=None, radius=12)
    icon(c, 'building', (270, 385), PRIMARY)
    c.text('软件开发实习岗', (314, 371), size=32, fill=INK, bold=True, anchor='lm')
    c.text('示例企业 · 春季实习批次', (314, 404), size=22, fill=MUTED, anchor='lm')
    c.path([(242, 428), (927, 428)], fill=BORDER, width=1)
    c.path([(506, 445), (506, 510)], fill=BORDER, width=1)
    c.path([(697, 445), (697, 510)], fill=BORDER, width=1)

    fields = (
        (242, '实习起止', '2027.03.08–06.18', 245),
        (529, '企业导师', '陈老师', 142),
        (722, '适用规则版本', '实习计划 V1.2', 188),
    )
    for x, label, value, width in fields:
        c.text(label, (x, 458), size=22, fill=MUTED, anchor='lm')
        c.text(value, (x, 494), size=26, fill=INK, bold=True, anchor='lm', max_width=width)

    c.rect((974, 337, 1286, 529), fill='#FFFAF1', outline='#EBD8BE', width=1, radius=13)
    c.ellipse((995, 359, 1029, 393), fill='#F9E9D2')
    icon(c, 'clock', (1012, 376), AMBER)
    c.text('确认截止', (1042, 377), size=25, fill=AMBER, bold=True, anchor='lm')
    c.text('2027.02.26 17:00', (995, 429), size=29, fill=INK, bold=True, anchor='lm', max_width=268)
    c.path([(995, 460), (1265, 460)], fill='#EBD8BE', width=1)
    c.text('逾期未确认将失效', (995, 491), size=22, fill=AMBER, anchor='lm')


def application_progress(c):
    c.rect((218, 195, 1286, 319), outline=BORDER, width=1, radius=13)
    c.text('办理进度', (242, 220), size=25, fill=INK, bold=True, anchor='lm')
    y = 256
    c.path([(350, y), (1152, y)], fill='#D0DBE9', width=3)
    c.path([(350, y), (882, y)], fill='#91B4E2', width=3)

    steps = (
        (350, '导师审核通过', 'done'),
        (615, '企业已预录用', 'done'),
        (882, '待学生确认', 'current'),
        (1152, '生成正式安排', 'next'),
    )
    for x, label, state in steps:
        if state == 'done':
            c.ellipse((x-13, y-13, x+13, y+13), fill='#E0F3EC')
            icon(c, 'check', (x, y), '#197153')
        elif state == 'current':
            c.ellipse((x-17, y-17, x+17, y+17), fill=BLUE_SOFT)
            c.ellipse((x-12, y-12, x+12, y+12), fill=PRIMARY)
            c.ellipse((x-4, y-4, x+4, y+4), fill=WHITE)
        else:
            c.ellipse((x-11, y-11, x+11, y+11), fill=WHITE, outline='#93A6BD', width=2)
        color = {'done': INK, 'current': PRIMARY, 'next': MUTED}[state]
        c.text(label, (x, 292), size=23, fill=color, bold=state=='current', anchor='mm')


def actions(c):
    c.rect((218, 546, 1286, 606), fill='#EFF5FE', outline='#D4E2F5', width=1, radius=10)
    c.ellipse((237, 559, 270, 592), fill='#DCEAFD')
    icon(c, 'info', (254, 576), PRIMARY)
    c.text('确认后', (286, 575), size=24, fill=PRIMARY, bold=True, anchor='lm')
    c.text('本批次其他未完成申请关闭并释放预留。确认成功后可在「我的安排」查看待到岗状态。',
           (375, 575), size=21, fill=INK, anchor='lm', max_width=885)

    c.text('提交后结果不明？', (219, 636), size=21, fill=MUTED, anchor='lm')
    c.text('查看原申请', (219, 668), size=23, fill=PRIMARY, bold=True, anchor='lm')
    c.path([(351, 657), (351, 679)], fill='#A2B3C8', width=1)
    c.text('查看我的安排', (370, 668), size=23, fill=PRIMARY, bold=True, anchor='lm')

    c.rect((937, 627, 1100, 682), fill=WHITE, outline='#B7C7DB', width=1, radius=9)
    c.text('放弃预录用', (1019, 654), size=23, fill=INK, anchor='mm')
    c.rect((1114, 627, 1286, 682), fill=PRIMARY, outline=None, radius=9)
    c.text('确认参加', (1187, 654), size=24, fill=WHITE, bold=True, anchor='mm')
    icon(c, 'arrow', (1261, 655), WHITE)


def draw_ui(canvas):
    shell(canvas)
    page_heading(canvas)
    application_progress(canvas)
    offer_details(canvas)
    actions(canvas)
