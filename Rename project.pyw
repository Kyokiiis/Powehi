"""Original local-only identity editor. Made by Cloudz Softworks."""
from pathlib import Path
import runpy,sys
import tkinter as tk
from tkinter import font as tkfont

def editor(parent,project):
    home=Path(project)
    api=runpy.run_path(str(home/"Studio/identity.py"))
    color={"base":"#10151d","card":"#19222e","edge":"#334252","label":"#aebdd0",
           "primary":"#f1f5fc","sun":"#ffbf88","green":"#8fdfcc","err":"#ffaca2"}
    parent.configure(bg=color["base"],padx=24,pady=22)
    parent.title("Project identity · Cloudz Softworks")
    parent.resizable(True,False)
    parent.columnconfigure(0,weight=1)
    def label(frame,txt,kind="primary",size=10,bold=False,bg=None,**kwargs):
        return tk.Label(frame,text=txt,fg=color[kind],bg=bg or frame.cget("bg"),
                        font=("Segoe UI",size,"bold" if bold else "normal"),
                        anchor="w",justify="left",bd=0,**kwargs)
    def button(frame,name,callback,primary=False):
        return tk.Button(frame,text=name,command=callback,font=("Segoe UI",10,"bold"),
            bg=color["sun"] if primary else "#273242",fg="#352016" if primary else color["primary"],
            activebackground="#ffcfaa" if primary else "#3a475b",activeforeground="#27211a" if primary else "white",
            highlightbackground=color["edge"],highlightcolor="#a5c9f3",highlightthickness=1,relief="flat",
            padx=17,pady=8,borderwidth=0,cursor="hand2",takefocus=True)
    outer=tk.Frame(parent,bg=color["base"]);outer.grid(row=0,column=0,sticky="ew");outer.columnconfigure(1,weight=1)
    label(outer,"Project name",size=16,bold=True).grid(row=0,column=0,sticky="w")
    label(outer,"LOCAL SOURCE",kind="green",size=9,bold=True).grid(row=0,column=1,sticky="e")
    card=tk.Frame(parent,bg=color["card"],padx=18,pady=19,highlightthickness=1,highlightbackground=color["edge"])
    card.grid(row=1,column=0,sticky="ew",pady=(18,21));card.columnconfigure(1,weight=1)
    parent.publisher=tk.PhotoImage(master=parent,data=api["icon_bytes"](home),format="png")
    parent.publisher_card=parent.publisher.subsample(24)
    parent.spiral=tk.PhotoImage(master=parent,data=api["product_bytes"](home),format="png")
    parent.spiral_card=parent.spiral.subsample(2)
    parent.iconphoto(False,parent.spiral,parent.spiral_card,parent.spiral.subsample(4),parent.spiral.subsample(8))
    mark=tk.Label(card,bg=color["card"],image=parent.spiral_card,bd=0,highlightthickness=0)
    mark.grid(row=0,column=0,rowspan=3,padx=(0,15))
    title=label(card,"",size=20,bold=True);title.grid(row=0,column=1,sticky="w")
    label(card," "+api["HEADER"],size=10,image=parent.publisher_card,compound="left").grid(row=1,column=1,sticky="w",pady=(2,0))
    label(card,"Based on Sunbird 0.9.0",size=9,kind="label").grid(row=2,column=1,sticky="w",pady=(3,0))
    label(parent,"Display name",size=10,bold=True).grid(row=2,column=0,sticky="w")
    initial,_=api["read_state"](home)
    state={"saved":initial}
    text=tk.StringVar(master=parent,value=initial)
    entry=tk.Entry(parent,textvariable=text,width=41,font=("Segoe UI",12),
                   bg="#1d2836",fg=color["primary"],insertbackground="white",selectbackground="#49668b",
                   selectforeground="white",relief="flat",highlightthickness=1,highlightbackground="#41516a",
                   highlightcolor="#abcaff",borderwidth=7)
    entry.grid(row=3,column=0,sticky="ew",pady=(7,0))
    hint=label(parent,"",size=9,kind="label",wraplength=440)
    hint.grid(row=4,column=0,sticky="ew",pady=(7,13))
    label(parent,"Changes your private source files only. No installation or restart.",kind="label",size=9,
          wraplength=447).grid(row=5,column=0,sticky="ew",pady=(0,16))
    buttons=tk.Frame(parent,bg=color["base"]);buttons.grid(row=6,column=0,sticky="ew");buttons.columnconfigure(0,weight=1)
    label(buttons,api["MADE"],kind="label",size=9).grid(row=0,column=0,sticky="w",padx=(0,18))
    reset=button(buttons,"Revert",lambda:text.set(state["saved"]))
    reset.grid(row=0,column=1,padx=(0,7))
    def render(*args):
        try:
            name=api["name_check"](text.get())
        except ValueError as error:
            title.configure(text=state["saved"]);save.configure(state="disabled")
            hint.configure(text=str(error),fg=color["err"]);return
        title.configure(text=name)
        changed=name!=state["saved"]
        save.configure(state="normal" if changed else "disabled")
        reset.configure(state="normal" if changed else "disabled")
        hint.configure(text=(name+" Settings" if changed else "Current name • edit above to change it."),fg=color["label"])
    def apply(*args):
        if save.cget("state")=="disabled":return
        try:
            name=api["name_check"](text.get())
            n=api["apply_name"](name,home)
            state["saved"]=name;text.set(name)
            hint.configure(text="Saved to "+str(n)+" files. Previous versions are in History.",fg=color["green"])
        except (OSError,ValueError,KeyError) as error:
            hint.configure(text=str(error)[:155],fg=color["err"])
    save=button(buttons,"Save name",apply,True);save.grid(row=0,column=2)
    text.trace_add("write",render);render()
    entry.bind("<Return>",apply)
    parent.bind("<Escape>",lambda *_:parent.destroy())
    parent.update_idletasks()
    parent.minsize(parent.winfo_reqwidth(),parent.winfo_reqheight())
    entry.focus_set();entry.selection_range(0,'end')
    return {"entry":entry,"title":title,"value":text,"save":save,"revert":reset,"hint":hint}

if __name__=="__main__":
    window=tk.Tk();window.withdraw()
    try:
        editor(window,Path(__file__).resolve().parent)
    except Exception as exc:
        from tkinter import messagebox
        messagebox.showerror("Project editor","Unable to open the local project. "+str(exc),parent=window)
        window.destroy();sys.exit(1)
    window.deiconify();window.mainloop()
