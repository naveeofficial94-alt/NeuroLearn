import sqlite3
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button

KV = '''
<MainScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 16
        spacing: 12
        Label:
            text: 'NeuroLearn'
            font_size: '28sp'
            bold: True
            color: .27,.20,.55,1
        Label:
            text: 'Your daily learning companion'
            color: .25,.22,.38,1
        Button:
            text: 'TASK MANAGEMENT'
            on_release: app.open_screen('tasks')
        Button:
            text: 'TIME MANAGEMENT'
            on_release: app.open_screen('time')
        Button:
            text: 'MOOD TRACKING'
            on_release: app.open_screen('mood')
        Button:
            text: 'PEER SUPPORT'
            on_release: app.open_screen('support')
        Label:
            text: 'Works offline • Data stays on this phone'
            font_size: '12sp'
<TasksScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 12
        spacing: 8
        Label:
            text: 'My Tasks'
            font_size: '22sp'
            size_hint_y: None
            height: 44
            color: .2,.17,.35,1
        BoxLayout:
            size_hint_y: None
            height: 48
            TextInput:
                id: task
                hint_text: 'Enter a task'
                multiline: False
            Button:
                text: 'Add'
                size_hint_x: .3
                on_release: root.add_task(task.text); task.text = ''
        ScrollView:
            GridLayout:
                id: items
                cols: 1
                size_hint_y: None
                height: self.minimum_height
                spacing: 5
        Button:
            text: 'Back'
            size_hint_y: None
            height: 45
            on_release: app.open_screen('home')
<TimeScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 12
        spacing: 8
        Label:
            text: 'Study Timetable'
            font_size: '22sp'
            size_hint_y: None
            height: 44
            color: .2,.17,.35,1
        TextInput:
            id: when
            hint_text: 'Time (e.g. 4:00 PM)'
            multiline: False
            size_hint_y: None
            height: 46
        TextInput:
            id: what
            hint_text: 'Study activity'
            multiline: False
            size_hint_y: None
            height: 46
        Button:
            text: 'Save Schedule'
            size_hint_y: None
            height: 45
            on_release: root.add_schedule(when.text, what.text); when.text=''; what.text=''
        ScrollView:
            GridLayout:
                id: items
                cols: 1
                size_hint_y: None
                height: self.minimum_height
        Button:
            text: 'Back'
            size_hint_y: None
            height: 45
            on_release: app.open_screen('home')
<MoodScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 12
        spacing: 10
        Label:
            text: 'How are you feeling today?'
            font_size: '22sp'
            color: .2,.17,.35,1
        GridLayout:
            cols: 2
            Button:
                text: '😊 Happy'
                on_release: root.save_mood('Happy')
            Button:
                text: '😐 Okay'
                on_release: root.save_mood('Okay')
            Button:
                text: '😟 Stressed'
                on_release: root.save_mood('Stressed')
            Button:
                text: '😴 Tired'
                on_release: root.save_mood('Tired')
        Label:
            id: history
            text: 'Your mood entries appear here.'
        Button:
            text: 'Back'
            size_hint_y: None
            height: 45
            on_release: app.open_screen('home')
<SupportScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 18
        spacing: 12
        Label:
            text: 'Peer Support'
            font_size: '22sp'
            color: .2,.17,.35,1
            size_hint_y: None
            height: 45
        Label:
            text: '• Everyone learns differently.\\n\\n• Break big tasks into small steps.\\n\\n• Ask a trusted person for help.\\n\\n• Take short breaks and celebrate progress.\\n\\n• Be kind and respectful to other learners.'
            halign: 'left'
            valign: 'top'
            text_size: self.width, None
            color: .2,.2,.28,1
        Button:
            text: 'Back'
            size_hint_y: None
            height: 45
            on_release: app.open_screen('home')
'''

class MainScreen(Screen): pass
class TasksScreen(Screen):
    def on_pre_enter(self): self.refresh()
    def add_task(self, text):
        if text.strip():
            db=App.get_running_app().db
            db.execute('INSERT INTO tasks(title,done) VALUES(?,0)',(text.strip(),)); db.commit(); self.refresh()
    def refresh(self):
        box=self.ids.items; box.clear_widgets()
        for tid,title,done in App.get_running_app().db.execute('SELECT id,title,done FROM tasks ORDER BY id DESC'):
            row=BoxLayout(size_hint_y=None,height=44)
            row.add_widget(Label(text=('✓ ' if done else '• ')+title,color=(.1,.1,.1,1)))
            b=Button(text='Undo' if done else 'Done',size_hint_x=.3); b.bind(on_release=lambda _,i=tid,d=done:self.toggle(i,d)); row.add_widget(b)
            x=Button(text='Delete',size_hint_x=.3); x.bind(on_release=lambda _,i=tid:self.delete(i)); row.add_widget(x); box.add_widget(row)
    def toggle(self,i,d):
        db=App.get_running_app().db; db.execute('UPDATE tasks SET done=? WHERE id=?',(0 if d else 1,i)); db.commit(); self.refresh()
    def delete(self,i):
        db=App.get_running_app().db; db.execute('DELETE FROM tasks WHERE id=?',(i,)); db.commit(); self.refresh()
class TimeScreen(Screen):
    def on_pre_enter(self): self.refresh()
    def add_schedule(self,t,a):
        if t.strip() and a.strip():
            db=App.get_running_app().db; db.execute('INSERT INTO schedule(time,activity) VALUES(?,?)',(t.strip(),a.strip())); db.commit(); self.refresh()
    def refresh(self):
        box=self.ids.items; box.clear_widgets()
        for sid,t,a in App.get_running_app().db.execute('SELECT id,time,activity FROM schedule ORDER BY id DESC'):
            row=BoxLayout(size_hint_y=None,height=42); row.add_widget(Label(text=f'{t} — {a}',color=(.1,.1,.1,1)))
            b=Button(text='Delete',size_hint_x=.3); b.bind(on_release=lambda _,i=sid:self.delete(i)); row.add_widget(b); box.add_widget(row)
    def delete(self,i):
        db=App.get_running_app().db; db.execute('DELETE FROM schedule WHERE id=?',(i,)); db.commit(); self.refresh()
class MoodScreen(Screen):
    def on_pre_enter(self): self.refresh()
    def save_mood(self,m):
        db=App.get_running_app().db; db.execute('INSERT INTO moods(mood,created) VALUES(?,?)',(m,datetime.now().strftime('%Y-%m-%d %H:%M'))); db.commit(); self.refresh()
    def refresh(self):
        rows=App.get_running_app().db.execute('SELECT mood,created FROM moods ORDER BY id DESC LIMIT 8').fetchall()
        self.ids.history.text='Recent moods:\n'+'\n'.join(f'{d} — {m}' for m,d in rows) if rows else 'No mood entries yet.'
class SupportScreen(Screen): pass
class NeuroLearnApp(App):
    def build(self):
        self.db=sqlite3.connect('neurolearn.db')
        self.db.execute('CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,title TEXT,done INTEGER)')
        self.db.execute('CREATE TABLE IF NOT EXISTS schedule(id INTEGER PRIMARY KEY,time TEXT,activity TEXT)')
        self.db.execute('CREATE TABLE IF NOT EXISTS moods(id INTEGER PRIMARY KEY,mood TEXT,created TEXT)'); self.db.commit()
        Builder.load_string(KV); sm=ScreenManager()
        for cls,name in [(MainScreen,'home'),(TasksScreen,'tasks'),(TimeScreen,'time'),(MoodScreen,'mood'),(SupportScreen,'support')]: sm.add_widget(cls(name=name))
        self.sm=sm; return sm
    def open_screen(self,name): self.sm.current=name
    def on_stop(self): self.db.close()
if __name__=='__main__': NeuroLearnApp().run()
