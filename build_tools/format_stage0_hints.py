"""Stage 0 pilot: readable, command-specific hover cards, keeping full dialogs."""
from pathlib import Path
from html import escape as e
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
# Each row isolates one token, option, or output field.
C={
 'uname -sr': [('uname','Unix name：查看当前内核报告的信息。'),('-s','显示内核名称，例如 Linux。'),('-r','显示内核发行版本，例如 5.15.0-91-generic。'),('-sr','两个短选项的合写，相当于 -s -r。')],
 'cat /etc/os-release':[('cat','concatenate：连接并输出文件内容。'),('/','路径以 / 开头，从根目录查找，称为绝对路径。'),('/etc/os-release','/etc 下名为 os-release 的文件，提供发行版信息。')],
 'ps -p 1 -o pid,comm':[('ps','process status：查看进程状态。'),('-p 1','只选择 PID 为 1 的进程；1 是 -p 的参数。'),('-o','指定需要显示的字段。'),('pid,comm','逗号分隔两个字段：进程编号、进程命令名称。')],
 'hostname':[('hostname','host name：主机名称。单独执行时打印当前主机名。'),('本条无参数','名称中的整段文字是命令名，不是文件路径。')],
 'uname -m':[('uname','查看当前内核报告的信息。'),('-m','machine：显示机器架构，例如 x86_64 或 aarch64。')],
 'uname -r':[('uname','查看当前内核报告的信息。'),('-r','release：显示内核发行版本；不是 Ubuntu 的发行版版本。')],
 'systemd-detect-virt':[('完整命令名','detect virtualization：检测虚拟化环境。连字符是名称的一部分。'),('检测结果','例如 vmware 或 wsl；none 表示工具没有检测到虚拟化。')],
 'mkdir -p ~/linux-lab/{src,build,logs}':[('mkdir','make directory：创建目录。'),('-p','一并创建缺失的上级目录；已有目录时不报错。'),('~','当前用户的家目录。'),('{src,build,logs}','Bash 花括号展开为三个路径，分别创建 src、build、logs。')],
 'cd ~/linux-lab':[('cd','change directory：改变当前 Shell 的工作目录。'),('~/linux-lab','家目录下的 linux-lab；~ 会由 Shell 展开。'),('后续影响','相对路径将从新工作目录开始解析，不会移动已有文件。')],
 'pwd':[('pwd','print working directory：打印当前工作目录。'),('输出形式','通常显示绝对路径，例如 /home/ubuntu/linux-lab。')],
 'ls -d */':[('ls','list：列出指定路径。'),('-d','显示目录自身，而不是展开列出其内部文件。'),('*/','Bash 匹配当前目录下的目录路径；末尾 / 要求目录，* 默认不匹配隐藏名称。')],
 'df -h .':[('df','disk free：查看文件系统的空间用量。'),('-h','human-readable：用 G、M 等便于阅读的单位显示。'),('.','当前工作目录。df 找到承载它的文件系统，不是统计此目录所有文件总大小。')],
 'command -v gcc make':[('command','Shell 内建命令。'),('-v','查询后面名称会如何被解析，找到外部程序时通常给出路径。'),('gcc / make','两个分别待查询的命令名，不是一个带空格的名称。')],
 'lab=$(mktemp -d)':[('lab=','把右侧结果保存到变量 lab，等号两侧不能加空格。'),('$(...)','命令替换：执行括号里的命令，取其标准输出。'),('mktemp -d','make temporary；-d 表示创建临时目录，并打印路径。')],
 'ls "$lab/sample" 2> "$lab/error.log"':[('ls','查看指定路径。'),('"$lab/sample"','先取变量 lab 的目录路径，再接 /sample；双引号保护参数边界。'),('2>','只把标准错误（描述符 2）写入右侧文件，存在时会截断。'),('"$lab/error.log"','错误日志路径。这里的 $lab 是变量展开，不是名为 lab 的目录。')],
 'cat "$lab/error.log"':[('cat','读取文件并把内容写到标准输出。'),('$lab','展开为之前保存的临时目录路径。'),('/error.log','接在目录路径后面的文件名。'),('双引号','保护展开后的完整路径，避免其中空格把参数拆开。')],
 'touch "$lab/sample"':[('touch','文件不存在时通常创建空文件；存在时通常更新时间戳。'),('"$lab/sample"','展开 lab 变量，取其中的 sample 文件；不是当前目录的 lab/sample。')],
 'ls "$lab/sample"':[('ls','列出指定路径。'),('"$lab/sample"','查看变量 lab 指定目录中的 sample，双引号保护路径。')],
}
STATUS=[('printf','print formatted：按格式输出。'),("'status=%s\\n'",'格式字符串：%s 放入一个字符串，\\n 产生换行；单引号保护格式文字。'),('"$?"','读取上一条命令的退出状态，并作为一个参数传入。'),('读取时机','必须紧接要观察的命令；后续命令会覆盖 $?。')]
O={
 'output-detail-0-1-1':('Linux 5.15.0-91-generic',[('Linux','内核名称。'),('5.15.0-91-generic','当前运行内核的版本标识，示例值。')]),
 'output-detail-0-1-2':('NAME="Ubuntu" / VERSION=...',[('NAME','发行版名称。'),('VERSION','发行版版本文字，不是内核版本。'),('双引号','文件中值的写法，cat 会原样显示。')]),
 'output-detail-0-1-3':('PID  COMMAND',[('PID → 1','初始用户空间进程的编号。'),('COMMAND → systemd','示例中该进程的名称。')]),
 'output-detail-0-2-2':('x86_64',[('x86_64','64 位 x86 架构标识。'),('信息来源','当前内核报告的机器架构，不是“是否有完整树莓派设备”的检查。')]),
 'output-detail-0-2-4':('vmware',[('vmware','工具检测到 VMware 虚拟化环境。'),('none','若显示 none，是没有检测到虚拟化，不是命令缺失。')]),
 'output-detail-0-3-4':('build/  logs/  src/',[('每一项','一个匹配到的目录路径。'),('末尾 /','对应本命令匹配目录的路径写法。'),('这些目录','来自前面 mkdir 创建的工作区，不是系统自动规定的全部目录。')]),
 'output-detail-0-3-5':('Filesystem  Size  Used  Avail  Use%  Mounted on',[('Filesystem','文件系统来源。'),('Size / Used','总容量 / 已用容量。'),('Avail','当前可用空间。'),('Use%','已使用比例。'),('Mounted on','挂载位置；整行描述承载当前路径的文件系统。')]),
}

def content(title,rows,more=False,mini=False):
    text='<span class="hint-command">'+e(title)+'</span>'
    if mini:text+='<span class="hint-mini-tree">'+e('mktemp -d\n│      └─ -d：创建目录\n└──────── 命令名：make temporary')+'</span>'
    text+='<span class="hint-parts">'+''.join('<span class="hint-part"><code class="hint-token">'+e(a)+'</code><span class="hint-meaning">'+e(b)+'</span></span>' for a,b in rows)+'</span>'
    if more:text+='<span class="hint-footnote">这里先看每部分的作用；点击蓝色图标，打开完整解释。</span>'
    return text

def main():
    total=0
    for kind in ('lessons','codes'):
        for path in sorted((ROOT/kind/'stage-0').glob('*.html')):
            s=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
            s.body['class']=list(dict.fromkeys(s.body.get('class',[])+['stage0-hints']))
            for tag,attr,href in [('link','href','../../assets/stage0-hints.css'),('script','src','../../assets/stage0-hints.js')]:
                if not s.select(f'{tag}[{attr}="{href}"]'):
                    item=s.new_tag(tag);item[attr]=href
                    if tag=='link':item['rel']='stylesheet'
                    else:item['defer']=''
                    s.head.append(item)
            for index,h in enumerate(s.select('.command-explanations h3'),1):
                c=h.select_one('code')
                if not c:continue
                cmd=c.get_text();rows=STATUS if cmd.startswith('printf ') and '"$?"' in cmd else C.get(cmd)
                if not rows:continue
                b=h.select_one('button.command-explain-button')
                if not b:
                    b=s.new_tag('button',type='button');b['class']=['command-explain-button'];b['aria-label']='解释命令';b.string='ⓘ';h.append(b)
                hint=b.find_parent(class_='explanation-hint')
                if hint is None:
                    hint=s.new_tag('span');hint['class']=['explanation-hint'];b.wrap(hint)
                tooltip=hint.select_one('.explanation-hint-text')
                if tooltip is None:
                    tooltip=s.new_tag('span');tooltip['class']=['explanation-hint-text'];tooltip['id']=f'stage0-{path.stem}-{index}-hint';tooltip['role']='tooltip';hint.append(tooltip)
                b['aria-describedby']=tooltip['id']
                tooltip.clear();tooltip.append(BeautifulSoup(content(cmd,rows,b.has_attr('data-explain'),cmd=='lab=$(mktemp -d)'),'html.parser'));total+=1
            for tooltip in s.select('.output-example .explanation-hint-text'):
                ident=tooltip['id']
                match=next((value for key,value in O.items() if ident.startswith(key+'-hint')),None)
                if match:
                    title,rows=match;tooltip.clear();tooltip.append(BeautifulSoup(content(title,rows),'html.parser'));total+=1
            with path.open('w',encoding='utf-8',newline='\n') as f:f.write(str(s))
    print(f'Updated 8 stage-0 pages; {total} structured hover cards.')

if __name__=='__main__':main()
