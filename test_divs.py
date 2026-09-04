import html.parser

class DivParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.div_stack = []
        
    def handle_starttag(self, tag, attrs):
        if tag == 'div':
            self.div_stack.append(self.getpos()[0])
            
    def handle_endtag(self, tag):
        if tag == 'div':
            if self.div_stack:
                self.div_stack.pop()

parser = DivParser()
lines = open('templates/editor.html', encoding='utf-8').read().split('\n')
parser.feed('\n'.join(lines))
print("Unclosed divs at lines:", parser.div_stack)
