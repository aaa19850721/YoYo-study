# -*- coding: utf-8 -*-
"""vocabulary.html 批量修正：
1) 替换不通顺/缺词/编号残留的例句；
2) 动词「形态」在过去式后补上过去分词。
每项替换都校验目标存在，动词过去分词必须能解析，避免误伤。
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HTML = os.path.join(ROOT, 'Vocabulary', 'vocabulary.html')

# (单词, 例句序号 0-based) -> 新例句
FIX = {
    # 拟声词 / 编号残句
    ('roar', 1): 'Roar! The lion made a loud, deep sound.',
    ('grunt', 1): 'Grunt! The pig made a low sound in the mud.',
    ('baa', 0): 'Baa! The sheep called to her little lamb.',
    ('bang', 0): 'Bang! The door shut quickly in the wind.',
    ('brrr', 0): 'Brrr! It is far too cold outside today.',
    ('grrr', 0): 'Grrr! The angry tiger showed its teeth.',
    ('grrr', 1): 'Grrr! The dog growled at the stranger.',
    ('hello', 1): 'Hello! I am so glad to see you.',
    ('shoo', 0): 'Shoo! Go away, little birds.',
    ('shoo', 1): 'Shoo! The farmer chased the birds from the seeds.',
    ('snap', 0): 'Snap! The crocodile closed its jaws quickly.',
    ('snap', 1): 'Snap! The dry branch broke under my foot.',
    ('woof', 0): 'Woof! The dog barked at the mailman.',
    ('woof', 1): 'Woof! Our puppy wants to go for a walk.',
    ('woosh', 0): 'Woosh! The water rushed out of the hose.',
    ('wheee', 0): 'Wheee! I went down the slide very fast.',
    ('zzz', 0): 'Zzz! Grandpa fell asleep on the sofa.',
    ('oops', 0): 'Oops! I dropped my ice cream.',
    ('oops', 1): 'Oops! I made a mistake in my drawing.',
    ('oompa', 0): 'Oompa, oompa! The brass band played a loud tune.',
    ('juggle', 0): 'We like to juggle balls at the show.',
    ('ooo', 0): 'Ooo! What a big surprise!',
    ('ah-choo', 0): 'Ah-choo! I sneezed three times in a row.',
    # 书名 / 作者版权信息残留
    ('holden', 0): 'Mrs Holden wrote this story for us.',
    ('sandra', 0): 'Sandra drew the pictures in this book.',
    ('morris', 0): 'Mr Morris lives next to our school.',
    ('anthony', 0): 'Anthony drew the pictures in this book.',
    ('elworthy', 0): 'Elworthy painted a big picture at our school.',
    ('by', 0): 'This book was written by Pam Holden.',
    ('by', 1): 'The story was written by Pam Holden.',
    ('write', 0): 'Pam Holden wrote this book for children.',
    ('write', 1): 'She wrote a letter to her friend.',
    ('illustrate', 0): 'Sandra Morris illustrated this picture book.',
    ('illustrate', 1): 'Anthony Elworthy illustrated this book.',
    ('pam', 0): 'Pam Holden wrote a book about a little dog.',
    ('pam', 1): 'Pam wrote a story about a little dog.',
    ('buddy', 1): 'Buddy likes to swim in the sea.',
    # 其他错乱 / 缺词
    ('time', 0): 'It is time for a swim after school.',
    ('time', 1): 'It is time for a swim.',
    ('forget', 0): 'I forgot to take my lunch to school.',
    ('fisherman', 1): 'Some fishermen take too much fish from the sea.',
    ('busy', 0): 'Busy Buddy is a book about a dog.',
    ('waterhole', 1): 'Owl said the meeting was at the waterhole.',
    ('party', 1): 'Parrot is having a party for the jungle animals.',
    ('houseboat', 0): 'We slept on a houseboat last summer.',
    ('head', 0): 'I see a head with a big hat.',
    ('head', 1): 'Put your hats on your heads.',
    ('fall', 0): 'Some days a big wind can make the leaves fall.',
    ('ink', 0): 'An octopus sprays ink to hide from its enemies.',
    ('clock', 1): 'Bells ring on a big clock in town.',
    ('town', 0): 'Bells ring on a big clock in town.',
    ('chocolate', 1): 'These trees give us something to make chocolate.',
    ('know', 1): 'Do you know where butterflies come from?',
    ('china', 1): 'This old puzzle game came from China.',
    ('lighthouse', 1): 'Lighthouses are all by the sea.',
    ('tower', 1): 'A lighthouse is tall and round like a tower.',
    ('hear', 1): 'People on boats hear the big noise.',
    ('stair', 0): 'The stairs go round and round up to the top.',
    ('lump', 0): 'Icebergs are big lumps of ice.',
    ('drop', 0): 'Put three drops of the liquid into the jug.',
    ('tangram', 0): 'A tangram is a very old puzzle from China.',
    ('puzzle', 0): 'A tangram is a very old puzzle game.',
    # 例句不含本词 / 词形不符
    ('little', 2): 'My little cup is smaller than yours.',
    ('basketball', 2): 'He plays basketball after school.',
    ('board', 0): 'You will have a board to help you float.',
    ('breathe', 1): 'You will find out how to breathe in the water.',
    ('hunt', 0): 'T Rex liked to hunt for food.',
    ('learn', 1): 'You will learn how to swim.',
    ('meet', 0): 'You will meet a teacher on the first day.',
    ('pteranodon', 0): 'A pteranodon had wings and could fly.',
    ('juice', 2): 'These oranges are full of juice.',
    ('sand', 2): 'We walked on the warm sand at the beach.',
    ('ice', 2): 'There was ice on the road after the storm.',
    ('mud', 2): 'Our shoes got covered in mud in the rain.',
    ('its', 2): 'The cat licked its paws clean after dinner.',
    ('us', 0): 'They asked us to play ball together.',
    ('would', 0): "Sam would not look at Grandpa's trick.",
    ('ice hockey', 2): 'The children played ice hockey on the frozen lake.',
    ('do', 1): 'Do not skate so fast!',
    ('underground', 0): 'Some animals make their homes underground.',
    ('sailboat', 0): 'Wind makes the sailboat go.',
    ('my', 2): 'That blue bike is my favourite.',
    ('smaller', 1): 'Which planet is smaller, Earth or Mars?',
    ('tallest', 1): 'That dinosaur was the tallest one in the book.',
    ('stronger', 2): 'Dad is stronger than anyone in my family.',
    ('strongest', 1): 'My brother is the strongest boy in his class.',
    ('longest', 0): 'This dinosaur was the longest one in the book.',
    ('longest', 1): 'The Yangtze is the longest river in China.',
    ('fiercest', 0): 'Some dinosaurs were the fiercest hunters of all.',
    ('fiercest', 1): 'The wolf was the fiercest animal in the forest.',
}

# 第二轮：序号残留、引号错乱、残句（0-based）
FIX.update({
    ('butterfly', 1): 'Butterflies have black spots on their wings.',
    ('trap', 0): 'The mouse was caught in the trap.',
    ('trip', 0): 'We had a fun trip to the beach.',
    ('path', 1): 'The string went along the path.',
    ('along', 0): 'We walked along the path to the park.',
    ('along', 1): 'Bees buzz as they fly along the flowers.',
    ('hexagon', 0): 'A hexagon has six sides.',
    ('star', 0): 'The star shines brightly in the night sky.',
    ('thursday', 0): 'We have a music class on Thursday.',
    ('week', 0): 'There are seven days in a week.',
    ('count', 0): 'Can you count the stars in the sky?',
    ('purple', 0): 'She painted the door purple.',
    ('hit', 1): 'I can hit the ball as far as I can.',
    ('crack', 1): 'Crack! The egg broke open.',
    ('wall', 0): 'We go up the wall on the rope.',
    ('whistle', 1): 'I can whistle a happy tune.',
    ('child', 0): '"We can hop," said the children.',
    ('we', 0): '"We can hop," said the rabbits.',
    ('can', 0): '"We can hop," said the rabbits.',
    ('bowl', 0): 'I like to bowl with my friends.',
    ('waterfall', 0): 'The waterfall is very noisy.',
    ('waterfall', 1): 'They found a waterfall there.',
    ('quiet', 0): 'The little mouse is quiet.',
    ('yell', 0): 'You can yell as loud as you can.',
    ('dig', 0): 'You can dig as deep as you can.',
    ('whisper', 0): 'You can whisper as quietly as you can.',
    ('loud', 0): 'You can yell as loud as you can.',
    ('far', 0): 'I can hit the ball as far as I can.',
    ('deep', 0): 'You can dig as deep as you can.',
    ('quietly', 0): 'You can whisper as quietly as you can.',
    ('dark', 0): 'Nights are dark, but stars are bright.',
    ('dark', 1): 'We could not see the clock in the dark.',
    ('log', 0): '"I can jump over this log," said the frog.',
    ('shine', 0): '"That\'s the sun shining," said the boy.',
    ('shine', 1): 'It shines over the sea at night.',
    ('forget', 1): 'I forgot to take my snack to school.',
    ('road', 1): 'Water can go over the roads.',
    ('alive', 0): 'The little bird is still alive.',
    ('thomas', 0): 'Thomas the bus can go very fast.',
    ('chihuahua', 0): 'My chihuahua is a very small dog.',
    ('rainy', 0): 'It was a rainy day.',
    ('la', 0): 'Listen to this: la la la la.',
    ('rat-a-tat', 0): 'They go like this: rat-a-tat, tat, tat, tat!',
    ('idea', 1): 'The writer had a good idea for a picture.',
    ('ballet', 0): 'She learns a dance called ballet.',
    ('message', 1): 'Owl has a message for the jungle animals.',
    ('town', 1): 'We were at a house in town.',
    ('myself', 0): '"No, I want to sail it here all by myself," said Tom.',
    ('tool', 0): 'A good way to work is to use tools.',
    ('tool', 1): 'A hammer is a useful tool.',
    ('soda', 0): 'You need baking soda, too.',
    ('baking', 0): 'You need baking soda to make the cake.',
    ('baking', 1): 'We need flour and milk for baking.',
    ('reader', 0): 'The pictures help the reader understand the story.',
    ('holden', 1): 'Mrs Holden wrote this book.',
    ('yes', 0): 'Yes, please!',
    ('yes', 1): '"Yes, I will hop over," said the kangaroo.',
    ('please', 0): 'Yes, please!',
    ('please', 1): '"Yes, please cut this rope," said the lion.',
    ('coach', 1): '"I can whistle," said the coach.',
    ('duckling', 1): '"Goodbye," said Mother Duck to the ducklings.',
    ('stripe', 0): '"I have stripes," said the tiger.',
    ('trunk', 0): '"It\'s my trunk," said the elephant.',
    ('player', 0): '"I can\'t whistle," said Tom to the players.',
    ('rabbit', 1): '"We can hop," said the rabbits.',
    ('no', 1): '"No, Tiger, you can\'t cross over," said the crocodile.',
    ('ow', 0): 'Ow! I hurt my finger.',
    ('ow', 1): 'Ow! I dropped the hot cup.',
})

FIX.update({
    ('so', 0): 'The car goes so fast.',
    ('quietly', 1): 'The clock was ticking quietly.',
    ('clock', 0): 'The clock was ticking quietly.',
    ('tick', 0): 'The clock was ticking quietly.',
    ('now', 1): '"I don\'t feel grumpy now," he said.',
    ('everything', 0): '"You can ride on everything!"',
    ('hut', 1): '"Could I help you build your hut in the tree?" asked Dad.',
    ('hate', 0): '"We hate mud," said the bird.',
    ('sleepy', 1): '"I\'m getting very sleepy," she said.',
    ('thirsty', 1): '"I\'m getting very thirsty," he said.',
    ('new', 1): '"You will grow a new tooth."',
    ('kangaroo', 1): '"We can hop," said the kangaroos.',
    ('goose', 1): '"I swim in this pond, too," said Goose.',
    ('thank', 1): '"Thank you, Fly," said the fish.',
    ('grasshopper', 1): '"We can hop," said the grasshoppers.',
    ('hop', 1): '"See me hop," said the rabbit.',
    ('kitchen', 0): '"I whistle in the kitchen," said Tom.',
})

# 不规则动词过去分词（规则动词直接用过去式）
PP = {
    'be': 'been', 'sing': 'sung', 'run': 'run', 'sleep': 'slept', 'blow': 'blown',
    'come': 'come', 'swim': 'swum', 'catch': 'caught', 'hit': 'hit', 'fly': 'flown',
    'read': 'read', 'ride': 'ridden', 'say': 'said', 'go': 'gone', 'write': 'written',
    'let': 'let', 'throw': 'thrown', 'see': 'seen', 'eat': 'eaten', 'drink': 'drunk',
    'sting': 'stung', 'hear': 'heard', 'feel': 'felt', 'have': 'had', 'get': 'got',
    'sit': 'sat', 'hide': 'hidden', 'hold': 'held', 'draw': 'drawn', 'dig': 'dug',
    'begin': 'begun', 'put': 'put', 'make': 'made', 'shake': 'shaken', 'fall': 'fallen',
    'drive': 'driven', 'grow': 'grown', 'shine': 'shone', 'forget': 'forgotten',
    'take': 'taken', 'lose': 'lost', 'burn': 'burnt', 'give': 'given', 'find': 'found',
    'cut': 'cut', 'build': 'built', 'hurt': 'hurt', 'wear': 'worn', 'feed': 'fed',
    'tell': 'told', 'bite': 'bitten', 'win': 'won', 'fight': 'fought', 'teach': 'taught',
    'learn': 'learnt', 'sell': 'sold', 'keep': 'kept', 'know': 'known', 'send': 'sent',
    'meet': 'met', 'ring': 'rung', 'wake': 'woken', 'leave': 'left', 'think': 'thought',
    'sweep': 'swept', 'bring': 'brought', 'lay': 'laid',
}


def norm(x):
    return re.sub(r'[^a-z0-9]', '', x.lower())


def main():
    s = open(HTML, encoding='utf-8').read()
    m = re.search(r'const WORDS=(\[.*?\]);\n', s, re.S)
    if not m:
        raise SystemExit('找不到 WORDS 数组')
    arr = json.loads(m.group(1))
    by = {w['word']: w for w in arr}

    # 1. 例句
    for (word, idx), new in FIX.items():
        if word not in by:
            raise AssertionError('找不到单词：' + word)
        exs = by[word]['exs']
        if idx >= len(exs):
            raise AssertionError('例句序号越界：%s %d' % (word, idx))
        exs[idx] = new
        if '过去式' not in by[word]['morph'] and word not in ('do',):
            # 非动词：新例句应含本词（正规化后）
            if norm(word) not in norm(new) and word not in ('ice hockey',):
                print('提示：例句未直接出现词形 %s -> %s' % (word, new))

    # 2. 过去分词
    n_pp = 0
    for w in arr:
        mo = w['morph']
        if '过去式' not in mo:
            continue
        if '过去分词' in mo:
            continue
        pm = re.search(r'过去式：([^；]+)；', mo)
        if not pm:
            raise AssertionError('形态格式异常：' + w['word'] + ' | ' + mo)
        past = pm.group(1)
        if past.endswith('ed'):
            pp = past
        else:
            pp = PP.get(w['word'])
            if not pp:
                raise AssertionError('缺少过去分词映射：%s -> %s' % (w['word'], past))
        w['morph'] = mo.replace('过去式：' + past + '；',
                                '过去式：' + past + '；过去分词：' + pp + '；', 1)
        n_pp += 1

    out = s[:m.start()] + 'const WORDS=' + json.dumps(arr, ensure_ascii=False) + ';\n' + s[m.end():]
    open(HTML, 'w', encoding='utf-8', newline='\n').write(out)
    print('例句替换 %d 条；动词补过去分词 %d 个' % (len(FIX), n_pp))


if __name__ == '__main__':
    main()
