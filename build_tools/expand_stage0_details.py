"""Expand the two previously paragraph-only stage-0 command dialogs."""
from pathlib import Path
from html import escape
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
def pre(text):return '<pre><code>'+escape(text)+'</code></pre>'
def para(text):return '<p>'+text+'</p>'
def heading(text):return '<h3>'+text+'</h3>'

mkdir=(
    para('这条命令在当前用户的家目录下准备一个实验工作区，并一次建立 <code>src</code>、<code>build</code>、<code>logs</code> 三个子目录。先看每段对应什么，再看 Bash 实际交给 mkdir 的参数。')
    +pre('mkdir -p ~/linux-lab/{src,build,logs}\n│     │  │           └─ 三个备选目录名，用逗号分开\n│     │  └───────────── ~ 是当前用户的家目录\n│     └──────────────── -p：补建缺失的上级目录\n└────────────────────── mkdir：make directory，创建目录')
    +heading('1．mkdir 与 -p 分别做什么')
    +para('<code>mkdir</code> 来自 <strong>make directory</strong>，即创建目录。<code>-p</code> 是 <code>--parents</code> 的短选项：路径中需要的父目录不存在时，一并创建；指定目录已经存在时，不因“目录已存在”报错。')
    +pre('需要建立的路径：\n/home/ubuntu/linux-lab/src\n             │         └─ 目标子目录\n             └─────────── 若 linux-lab 不存在，-p 会补建它')
    +para('例如第一次运行时，<code>linux-lab</code> 和三个子目录都可能不存在；第二次运行同一条命令时，这些目录可以继续保留。<code>-p</code> 不会清空已有文件，也不会自动给予你无权访问的位置写入权限。')
    +heading('2．~、/ 和花括号由谁解释')
    +para('<code>~</code> 在这里由 Bash 展开为当前用户家目录。下面用虚构用户 <code>ubuntu</code> 举例，假设家目录是 <code>/home/ubuntu</code>。<code>/</code> 分隔路径层级；<code>linux-lab</code> 是本课选择的工作区名字，可以自己取名。')
    +para('<code>{src,build,logs}</code> 是 Bash 的<strong>花括号展开</strong>。逗号分隔三个备选名字，公共前缀会各复制一次。这一步是 Shell 准备参数，不是 mkdir 自己识别一组大括号。')
    +pre('原来的一个写法：\n~/linux-lab/{src,build,logs}\n\n先按花括号展开：\n~/linux-lab/src\n~/linux-lab/build\n~/linux-lab/logs\n\n再展开家目录（本例）：\n/home/ubuntu/linux-lab/src\n/home/ubuntu/linux-lab/build\n/home/ubuntu/linux-lab/logs')
    +heading('3．mkdir 最后收到的命令相当于什么')
    +pre('mkdir -p /home/ubuntu/linux-lab/src /home/ubuntu/linux-lab/build /home/ubuntu/linux-lab/logs\n      │  └─────────────────────────────── 三个目录路径参数\n      └────────────────────────────────── 一个选项参数')
    +para('这不是在磁盘上创建一个名字叫 <code>{src,build,logs}</code> 的目录。mkdir 接收到的是选项 <code>-p</code> 和三条展开后的路径；成功后，目录关系如下。')
    +pre('/home/ubuntu/\n└─ linux-lab/\n   ├─ src/     源码输入\n   ├─ build/   构建结果\n   └─ logs/    运行与错误记录')
    +heading('4．执行后为什么没有文字')
    +para('mkdir 成功时通常不输出文字，它的主要结果是目录已经存在。可以另外用下面的命令核对；若工作区中只有本课新建的三个子目录，列表会包含这三项。已有其他目录时也可能一起显示。')
    +pre('ls -d ~/linux-lab/*/\n\n# 示例中的目录路径\n/home/ubuntu/linux-lab/build/\n/home/ubuntu/linux-lab/logs/\n/home/ubuntu/linux-lab/src/')
    +heading('5．这个例子里，引号应放在哪里')
    +para('把 <code>"~/linux-lab/{src,build,logs}"</code> 整段包进双引号，会阻止这里的波浪号和花括号按原写法展开。需要引用家目录变量时，可以写成下面这样：引用保护 <code>$HOME</code>，花括号仍放在引号外。')
    +pre('mkdir -p "$HOME/linux-lab"/{src,build,logs}')
    +para('<code>$HOME</code> 是读取家目录变量；双引号保护展开后的路径。这里没有把花括号中的名字写成带空格的一串文字，逗号两边也不需要加空格。')
)

ls_dirs=(
    para('这条命令列出<strong>当前工作目录下匹配到的子目录路径</strong>。关键有两步：Bash 先把 <code>*/</code> 换成实际路径，随后 ls 用 <code>-d</code> 显示这些目录本身。')
    +pre('ls -d */\n│  │  │└─ /：要求匹配到的路径能作为目录\n│  │  └── *：文件名匹配模式\n│  └───── -d：显示目录本身\n└──────── ls：list，列出路径')
    +heading('1．先用一份目录结构想象输入')
    +pre('当前目录 linux-lab/\n├─ src/\n│  └─ main.c\n├─ build/\n│  └─ hello\n├─ logs/\n│  └─ run.log\n├─ README.txt\n└─ .cache/     隐藏目录')
    +para('<code>*</code> 在本课默认 Bash 设置下匹配名称，但不会匹配名称开头的点。后面的 <code>/</code> 要求目录路径，所以普通文件 <code>README.txt</code> 不在匹配结果里，隐藏目录 <code>.cache</code> 默认也不在。指向目录的符号链接也可能被匹配。')
    +heading('2．Bash 先展开，ls 后执行')
    +pre('你输入：\nls -d */\n\nBash 准备出的参数示意：\nls -d build/ logs/ src/\n      └───────┬───────┘\n              └─ 每项是独立的目录路径参数')
    +para('ls 不需要自己拿到星号再遍历查找。它在这里接收的是 Shell 匹配出的路径。因为匹配发生在当前工作目录，先 <code>cd</code> 到哪里会直接影响结果；实际排序也可能受环境设置影响。')
    +heading('3．-d 为什么不能省掉')
    +para('<code>-d</code> 是 <code>--directory</code> 的短选项，要求列出目录自身，而不是进入这些目录显示内部条目。对上面的示例，两个写法的观察对象不同。')
    +pre('ls -d */\n# 看目录路径本身，示例：\nbuild/  logs/  src/\n\nls */\n# 通常按各目录显示里面的内容，例如：\nbuild/:\nhello\n\nlogs/:\nrun.log\n\nsrc/:\nmain.c')
    +heading('4．不要把 */ 与 . 混在一起')
    +pre('ls -d */   → 当前目录下匹配到的子目录路径\nls -d .    → 当前目录本身，通常显示 .\nls         → 列出当前目录里的非隐藏条目，也包括普通文件')
    +para('<code>.</code> 是一个具体路径，表示当前目录；<code>*/</code> 是一个先由 Shell 匹配的模式。它们都不是软件包名，也不需要提前创建一个字面上叫星号的目录。')
    +heading('5．没有子目录时会怎样')
    +para('在本课默认 Bash 设置下，如果没有任何匹配，<code>*/</code> 通常保留为字面量；ls 便可能报告找不到这个路径。这个结果不等于 ls 没有安装。Bash 的 <code>nullglob</code>、<code>failglob</code> 等设置会改变无匹配时的行为，本课不需要更改它们。')
    +para('同样，不要为“保护参数”而直接改成 <code>ls -d "*/"</code>：这里的引号会阻止文件名展开，让星号成为普通字符。变量路径需要引用，与有意使用通配符是两种不同情形。')
)

def main():
    bodies={'command-reference-0-3-1-1':mkdir,'command-reference-0-3-3-1':ls_dirs}
    changed=0
    for kind in ('lessons','codes'):
        path=ROOT/kind/'stage-0/0-3.html'
        soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
        for ident,body in bodies.items():
            target=soup.find(id=ident).select_one('.command-dialog-body')
            target.clear();target.append(BeautifulSoup(body,'html.parser'));changed+=1
        with path.open('w',encoding='utf-8',newline='\n') as f:f.write(str(soup))
    print(f'Expanded {changed} dialog bodies across lesson and lab pages.')

if __name__=='__main__':main()
