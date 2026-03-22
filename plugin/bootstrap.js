var ZoteraX = {
    addedElementIDs: [],

    log(msg) {
        Zotero.debug("Zotera-X: " + msg);
    },

    addToWindow(window) {
        let doc = window.document;

        // Context menu item
        let menuitem = doc.createXULElement('menuitem');
        menuitem.id = 'zotera-x-translate-menuitem';
        menuitem.setAttribute('label', '🌐 Translate Paper to Chinese (Dual View)');
        
        menuitem.addEventListener('command', () => {
            this.translatePDF();
        });

        // Add to item context menu. In Zotero 7/8 it is 'zotero-itemmenu'
        let itemmenu = doc.getElementById('zotero-itemmenu');
        if (itemmenu) {
            itemmenu.appendChild(menuitem);
            this.addedElementIDs.push(menuitem.id);
            this.log("Added menuitem to zotero-itemmenu");
        } else {
            this.log("Cannot find zotero-itemmenu");
        }
    },

    addToAllWindows() {
        var windows = Zotero.getMainWindows();
        for (let win of windows) {
            if (!win.ZoteroPane) continue;
            this.addToWindow(win);
        }
    },

    removeFromWindow(window) {
        let doc = window.document;
        for (let id of this.addedElementIDs) {
            let el = doc.getElementById(id);
            if (el) el.remove();
        }
    },

    removeFromAllWindows() {
        var windows = Zotero.getMainWindows();
        for (let win of windows) {
            if (!win.ZoteroPane) continue;
            this.removeFromWindow(win);
        }
    },

    async translatePDF() {
        const ZoteroPane = Zotero.getActiveZoteroPane();
        const items = ZoteroPane.getSelectedItems();
        if (!items || items.length === 0) return;

        const item = items[0];
        if (!item.isAttachment() || !item.attachmentPath?.endsWith(".pdf")) {
            Zotero.alert(null, "Zotera-X", "Please select a PDF attachment.");
            return;
        }

        const pdfPath = item.getFilePath();
        this.log("Sending translation request for " + pdfPath);

        ZoteroPane.displayErrorMessage("Starting Translation...");

        try {
            const response = await fetch("http://127.0.0.1:8888/translate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ file_path: pdfPath })
            });

            if (!response.ok) throw new Error("Server error: " + response.status);

            const data = await response.json();
            const dualPdfPath = data.output_path;

            let parentItem = item.parentItem || item;
            
            // Just import the file first
            let attachmentItem = await Zotero.Attachments.importFromFile({
                file: dualPdfPath
            });

            // If it returns an ID, get the item
            if (typeof attachmentItem === 'number' || typeof attachmentItem === 'string') {
                attachmentItem = Zotero.Items.get(attachmentItem);
            }

            // Manually link to the parent item
            if (attachmentItem) {
                attachmentItem.parentID = parentItem.id;
                attachmentItem.setField('title', "Translated (Dual) - " + item.getField('title'));
                await attachmentItem.saveTx();
                ZoteroPane.viewAttachment(attachmentItem.id);
            }
            
            ZoteroPane.displayErrorMessage("Translation completed!");
        } catch (e) {
            Zotero.alert(null, "Zotera-X Error", e.message + "\n\nMake sure the local Python backend server is running.");
        }
    }
};

function install() {}

function uninstall() {}

function startup({ id, version, rootURI }) {
    ZoteraX.log("Startup initiated");
    ZoteraX.addToAllWindows();
}

function onMainWindowLoad({ window }) {
    ZoteraX.addToWindow(window);
}

function onMainWindowUnload({ window }) {
    ZoteraX.removeFromWindow(window);
}

function shutdown() {
    ZoteraX.log("Shutdown initiated");
    ZoteraX.removeFromAllWindows();
}
