"""Shared terminal colors and tokenization for the PDF and faithful log views."""
import re
from pygments import lex
from pygments.formatters import LatexFormatter
from pygments.lexers import YamlLexer, JsonLexer, PythonLexer, DockerLexer
from pygments.style import Style
from pygments.token import Token, Text, Comment, Keyword, Name, String, Number, Generic, Operator

BACKGROUND='#111318'
FOREGROUND='#e6edf3'
class TerminalStyle(Style):
    background_color=BACKGROUND
    default_style=''
    styles={Text:FOREGROUND,Comment:'#8b949e',Keyword:'#c4b5fd',Name:FOREGROUND,
            Name.Builtin:'#7dd3fc',Name.Attribute:'#c4b5fd',Name.Variable:'#f2cc8f',
            Name.Tag:'#7dd3fc',String:'#a5d6a7',Number:'#f2cc8f',Operator:'#89ddff',
            Generic.Prompt:'#6ee7b7',Generic.Heading:'bold #7dd3fc',
            Generic.Inserted:'#a5d6a7',Generic.Error:'#fca5a5',Generic.Output:FOREGROUND}

COMMANDS={'kubectl','docker','kind','psql','sh','bash','curl','wget','nslookup','printenv','cat','printf','base64','python3','sudo','export','echo'}
VERBS={'apply','get','describe','create','delete','patch','exec','run','logs','rollout','restart','status','scale','wait','config','set-context','version','cluster','namespace','deployment','statefulset','resourcequota','secret','generic','decode'}
SHELL=re.compile(r"'(?:[^']*)'|\"(?:\\.|[^\"\\])*\"|\s+|[|;&<>]+|\\$|\\|[^\s|;&<>]+")
OUTPUT=re.compile(r'\b(?:FailedCreate|Error|ERROR|Warning|forbidden|exceeded|Unhealthy)\b|\b(?:Ready|Running|Bound|Succeeded|True|PASS|created|configured|unchanged|restarted|deleted|scaled)\b|\b\d+(?:\.\d+)*(?:Gi|Mi|s|m)?\b')

def shell(line):
    for m in SHELL.finditer(line):
        value=m.group()
        if value.isspace(): token=Text
        elif value.startswith('#'): token=Comment
        elif value.startswith(("'",'"')): token=String
        elif value.startswith('-'):
            if '=' in value:
                flag,arg=value.split('=',1)
                yield Name.Attribute,flag;yield Operator,'=';yield Name.Variable,arg;continue
            token=Name.Attribute
        elif value in COMMANDS or value.endswith(('/kubectl','/kind','/python3')): token=Name.Builtin
        elif value in VERBS: token=Keyword
        elif value in {'|','&&',';','>','<','\\'}: token=Operator
        elif value=='$': token=Generic.Prompt
        elif re.fullmatch(r'\d+(?:\.\d+)?',value): token=Number
        else: token=Name.Variable
        yield token,value

def tokens(content,mode='transcript'):
    if mode in {'python','docker'}:
        yield from lex(content, (PythonLexer if mode=='python' else DockerLexer)(stripnl=False,ensurenl=False))
        return
    if mode in {'yaml','json'}:
        lexer=YamlLexer(stripnl=False,ensurenl=False) if mode=='yaml' else JsonLexer(stripnl=False,ensurenl=False)
        yield from lex(content,lexer)
        return
    command_continuation=False
    for line in content.splitlines(keepends=True):
        has_newline=line.endswith('\n');body=line[:-1] if has_newline else line
        is_command=mode=='shell' or body.startswith('$ ') or command_continuation
        if body.lstrip().startswith('#'):
            yield Comment,body
        elif is_command:
            yield from shell(body)
        elif re.match(r'^\s*(?:NAME\s|NAMESPACE\s|CAPACITY\s|Resource\s|Type\s|id\s*\|)',body):
            yield Generic.Heading,body
        else:
            pos=0
            for m in OUTPUT.finditer(body):
                yield Generic.Output,body[pos:m.start()]
                value=m.group()
                token=Number if value[0].isdigit() else (Generic.Error if re.match(r'FailedCreate|Error|ERROR|Warning|forbidden|exceeded|Unhealthy',value) else Generic.Inserted)
                yield token,value;pos=m.end()
            yield Generic.Output,body[pos:]
        command_continuation=is_command and body.rstrip().endswith('\\')
        if has_newline:yield Text,'\n'

def token_color(token):
    while token not in TerminalStyle.styles and token.parent:token=token.parent
    style=TerminalStyle.styles.get(token,FOREGROUND)
    return next((part for part in style.split() if part.startswith('#')),FOREGROUND)

FORMATTER=LatexFormatter(style=TerminalStyle,commandprefix='TP',nobackground=True)
def latex(content,mode='transcript',small=False):
    from io import StringIO
    pieces=[(token,value[i:i+16]) for token,value in tokens(content,mode) for i in range(0,len(value),16)]
    assert ''.join(value for _,value in pieces)==content,'Highlighting must preserve recorded text'
    output=StringIO()
    # FancyVerb needs the closing delimiter on its own line; preserve the final output line.
    rendered=pieces if content.endswith('\n') else pieces+[(Text,'\n')]
    FORMATTER.format(rendered,output)
    verbatim=output.getvalue()
    options=r'commandchars=\\\{\},breaklines=true,breakanywhere=true,baselinestretch=1,fontsize='+ (r'\scriptsize' if small else r'\small')
    verbatim=re.sub(r'\\begin\{Verbatim\}\[[^\n]*\]',lambda _:r'\begin{Verbatim}['+options+']',verbatim,count=1)
    return r'\begin{tcolorbox}[terminalbox]\color{codefg}'+'\n'+verbatim+r'\end{tcolorbox}'
