
vim.opt.number = true
vim.opt.relativenumber = true
vim.opt.mouse = ""
vim.opt.splitright = true
vim.opt.splitbelow = true
vim.opt.expandtab = true
vim.opt.tabstop = 4
vim.opt.shiftwidth = 4

-- Explorador de archivos
vim.g.netrw_banner = 0
vim.g.netrw_liststyle = 3
vim.g.netrw_winsize = 25
vim.g.netrw_browse_split = 4

-- Distribución de paneles
vim.keymap.set("n", "<F2>", function()
    vim.cmd("Lexplore")
end)

-- Terminal inferior
vim.keymap.set("n", "<F3>", function()
    vim.cmd("botright 12split")
    vim.cmd("terminal")
    vim.cmd("startinsert")
end)

-- Abrir archivos desde netrw en una ventana de edición (no en terminal/netrw)
vim.api.nvim_create_autocmd("FileType", {
    pattern = "netrw",
    callback = function()
        for _, win in ipairs(vim.api.nvim_tabpage_list_wins(0)) do
            local buf = vim.api.nvim_win_get_buf(win)
            local bt = vim.bo[buf].buftype
            local ft = vim.bo[buf].filetype
            if bt ~= "terminal" and bt ~= "nofile" and ft ~= "netrw" then
                vim.g.netrw_chgwin = vim.api.nvim_win_get_number(win)
                return
            end
        end
    end,
})

-- Ejecutar archivo Python actual
vim.keymap.set("n", "<F5>", function()
    vim.cmd("write")
    local file = vim.fn.shellescape(
        vim.fn.expand("%:p")
    )
    local python = vim.fn.executable(".venv/bin/python") == 1
        and ".venv/bin/python" or "python3"

    vim.cmd("botright 12split")
    vim.cmd("terminal " .. python .. " " .. file)
end)

-- Salir del modo terminal
vim.keymap.set("t", "<Esc><Esc>", [[<C-\><C-n>]])

-- Navegación entre paneles
for _, key in ipairs({"h", "j", "k", "l"}) do
    vim.keymap.set("n", "<C-" .. key .. ">", "<C-w>" .. key)
end

