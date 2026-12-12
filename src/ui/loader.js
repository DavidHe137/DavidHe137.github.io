// Loading moment: warm dark veil with the name and a hairline progress bar; lifts when the
// environment is ready (characters stream in after).
export class Loader {
	constructor(name) {
		this.el = document.getElementById("loader");
		if (this.el) {
			this.bar = this.el.querySelector(".bar i");
			const n = this.el.querySelector(".name");
			if (n && name) n.textContent = name;
		}
		this.value = 0;
	}
	progress(p) {
		this.value = Math.max(this.value, Math.min(1, p));
		if (this.bar) this.bar.style.transform = `scaleX(${this.value})`;
	}
	done() {
		this.progress(1);
		if (!this.el) return;
		this.el.classList.add("done");
		setTimeout(() => this.el.remove(), 2200);
	}
}
