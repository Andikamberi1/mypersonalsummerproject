// ═══════════════════════════════════════════════
// INSTABUILT — Game Engine
// ═══════════════════════════════════════════════

var Game = {
  // ── State ──
  player: null,
  remotePlayers: {},
  currentLocation: 'factory',
  maps: {},
  canvas: null, ctx: null,
  minimapCanvas: null, minimapCtx: null,
  animFrame: null,
  keys: {},
  camera: { x: 0, y: 0 },
  running: false,
  paused: false,
  channel: null,
  lastBroadcast: 0,
  BROADCAST_INTERVAL: 100,

  // ── Tile config ──
  TILE: 32,
  TILE_TYPES: {
    0: { name: 'Floor', color: '#1a1a2e', walkable: true },
    1: { name: 'Wall', color: '#2a2a3e', walkable: false },
    2: { name: 'Workstation', color: '#1e3a5f', walkable: true, interact: true },
    3: { name: 'Conveyor', color: '#2d2d1f', walkable: true },
    4: { name: 'Storage', color: '#2a1f1f', walkable: false },
    5: { name: 'Desk', color: '#1f2a1f', walkable: true, interact: true },
    6: { name: 'Meeting Table', color: '#2a2a1f', walkable: false },
    7: { name: 'Vehicle Pad', color: '#1f1f2a', walkable: true },
    8: { name: 'Building Frame', color: '#3a3020', walkable: true, interact: true },
    9: { name: 'Crane Base', color: '#3a2020', walkable: false, interact: true },
    10: { name: 'Door', color: '#3a3a20', walkable: true },
    11: { name: 'Loading Bay', color: '#2a2a3a', walkable: true, interact: true },
    12: { name: 'Break Room', color: '#1f2a2a', walkable: true },
    13: { name: 'Office Chair', color: '#1f2830', walkable: true },
    14: { name: 'Supply Shelf', color: '#301f2a', walkable: false },
    15: { name: 'Assembly Line', color: '#2a2a10', walkable: true, interact: true }
  },

  // ═══════════ INIT ═══════════
  init: function() {
    var self = this;
    // Set up player
    var playerName = currentUser.email ? currentUser.email.split('@')[0] : 'Employee';
    this.player = {
      id: currentUser.id,
      name: playerName,
      career: null,
      level: 1,
      xp: 0,
      balance: 2500,
      reputation: 0,
      contractsDone: 0,
      x: 6, y: 8,
      dir: 'down',
      color: '#f59e0b',
      task: null,
      taskProgress: 0
    };

    // Build maps
    this.buildMaps();

    // Set up canvas
    this.canvas = document.getElementById('game-canvas');
    this.ctx = this.canvas.getContext('2d');
    this.minimapCanvas = document.getElementById('minimap-canvas');
    this.minimapCtx = this.minimapCanvas.getContext('2d');
    this.resizeCanvas();

    // Listeners
    window.addEventListener('resize', function() { self.resizeCanvas(); });
    document.addEventListener('keydown', function(e) { self.onKeyDown(e); });
    document.addEventListener('keyup', function(e) { self.onKeyUp(e); });

    // Top bar
    this.updateTopBar();

    // Show career modal
    this.showCareerModal();

    // Start game loop
    this.running = true;
    this.paused = false;
    this.loop();

    // Set up Supabase realtime
    this.setupRealtime();

    // Navigation buttons
    this.bindNavButtons();
  },

  bindNavButtons: function() {
    var self = this;
    document.querySelectorAll('.nav-btn').forEach(function(btn) {
      btn.addEventListener('click', function() {
        var screen = this.dataset.screen;
        if (screen === 'contracts-screen') self.renderContracts();
        if (screen === 'profile-screen') self.renderProfile();
        if (screen === 'leaderboard-screen') self.renderLeaderboard();
      });
    });
  },

  // ═══════════ MAPS ═══════════
  buildMaps: function() {
    var T = {
      '.': 0, '#': 1, 'W': 2, 'C': 3, 'S': 4, 'D': 5, 'M': 6,
      'V': 7, 'F': 8, 'R': 9, 'O': 10, 'L': 11, 'B': 12, 'H': 13,
      'P': 14, 'A': 15
    };

    // Factory Floor (40x30)
    var factoryStr = [
      '########################################',
      '#......................................#',
      '#..WW..WW..WW..WW..WW......BBB........#',
      '#..AA..AA..AA..AA..AA......BBB........#',
      '#..CC..CC..CC..CC..CC......BBB........#',
      '#......................................#',
      '#..SSSS......SSSS......SSSS...........#',
      '#..SSSS......SSSS......SSSS...........#',
      '#..SSSS......SSSS......SSSS...........#',
      '#......................................#',
      '#......................................#',
      '#..WW..WW..WW......PP..PP..PP........#',
      '#..AA..AA..AA......PP..PP..PP........#',
      '#..CC..CC..CC......PP..PP..PP........#',
      '#......................................#',
      '#......................................#',
      '#...SSSSSSS...........SSSSSSS........#',
      '#...SSSSSSS...........SSSSSSS........#',
      '#...SSSSSSS...........SSSSSSS........#',
      '#......................................#',
      '#......................................#',
      '#..WW........PP..PP........WW........#',
      '#..AA........PP..PP........AA........#',
      '#..CC........PP..PP........CC........#',
      '#......................................#',
      '#......................................#',
      '#............BBB.BBB.................#',
      '#............BBB.BBB.................#',
      '#............BBB.BBB.................#',
      '########################################'
    ];

    // Warehouse (32x24)
    var warehouseStr = [
      '################################',
      '#...........######.............#',
      '#..LL.......#SSSS#......LL....#',
      '#..LL.......#SSSS#......LL....#',
      '#..LL.......#SSSS#......LL....#',
      '#...........######.............#',
      '#..............................#',
      '#...SSSSSS........SSSSSS......#',
      '#...SSSSSS........SSSSSS......#',
      '#...SSSSSS........SSSSSS......#',
      '#..............................#',
      '#..............................#',
      '#...VVVV.........VVVV.........#',
      '#...VVVV.........VVVV.........#',
      '#...VVVV.........VVVV.........#',
      '#..............................#',
      '#..............................#',
      '#...PP..PP..PP..PP..PP..PP...#',
      '#...PP..PP..PP..PP..PP..PP...#',
      '#...PP..PP..PP..PP..PP..PP...#',
      '#..............................#',
      '#............LL...............#',
      '#............LL...............#',
      '################################'
    ];

    // Office (24x18)
    var officeStr = [
      '########################',
      '#......................#',
      '#..DD..DD....DD..DD...#',
      '#..HH..HH....HH..HH...#',
      '#......................#',
      '#......................#',
      '#..MMMM......MMMM.....#',
      '#..MMMM......MMMM.....#',
      '#......................#',
      '#......................#',
      '#..DD..DD....DD..DD...#',
      '#..HH..HH....HH..HH...#',
      '#......................#',
      '#......................#',
      '#...BBB..BBB..BBB.....#',
      '#...BBB..BBB..BBB.....#',
      '#......................#',
      '########################'
    ];

    // Construction Site (36x28)
    var siteStr = [
      '####################################',
      '#..................................#',
      '#...FFFFFF....FFFFFF....FFFFFF....#',
      '#...FFFFFF....FFFFFF....FFFFFF....#',
      '#...FFFFFF....FFFFFF....FFFFFF....#',
      '#..................................#',
      '#..................................#',
      '#......RR...............RR........#',
      '#......RR...............RR........#',
      '#......RR...............RR........#',
      '#..................................#',
      '#..................................#',
      '#...FFFFFF................FFFFFF..#',
      '#...FFFFFF................FFFFFF..#',
      '#...FFFFFF................FFFFFF..#',
      '#..................................#',
      '#..................................#',
      '#..............PP..PP.............#',
      '#..............PP..PP.............#',
      '#..............PP..PP.............#',
      '#..................................#',
      '#..................................#',
      '#...FFFFFF....FFFFFF....FFFFFF...#',
      '#...FFFFFF....FFFFFF....FFFFFF...#',
      '#...FFFFFF....FFFFFF....FFFFFF...#',
      '#..................................#',
      '#..................................#',
      '####################################'
    ];

    this.maps.factory = this.parseMap(factoryStr, T);
    this.maps.warehouse = this.parseMap(warehouseStr, T);
    this.maps.office = this.parseMap(officeStr, T);
    this.maps.construction = this.parseMap(siteStr, T);
  },

  parseMap: function(lines, T) {
    var map = [];
    for (var y = 0; y < lines.length; y++) {
      map[y] = [];
      for (var x = 0; x < lines[y].length; x++) {
        map[y][x] = T[lines[y][x]] !== undefined ? T[lines[y][x]] : 0;
      }
    }
    return map;
  },

  getMap: function() { return this.maps[this.currentLocation]; },

  // ═══════════ CANVAS ═══════════
  resizeCanvas: function() {
    var wrap = document.querySelector('.game-canvas-wrap');
    if (!wrap) return;
    this.canvas.width = wrap.clientWidth;
    this.canvas.height = wrap.clientHeight;
  },

  // ═══════════ GAME LOOP ═══════════
  loop: function() {
    if (!this.running) return;
    var self = this;
    this.animFrame = requestAnimationFrame(function() { self.loop(); });
    if (this.paused) return;
    this.update(Date.now());
    this.render();
  },

  update: function(now) {
    var p = this.player;
    if (!p) return;

    var dx = 0, dy = 0;
    var GAME_KEYS = ['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight',
      'KeyE','KeyF','Enter','Tab','Escape'];
    var speed = 3.5;

    if (this.keys['KeyW'] || this.keys['ArrowUp']) dy = -speed;
    if (this.keys['KeyS'] || this.keys['ArrowDown']) dy = speed;
    if (this.keys['KeyA'] || this.keys['ArrowLeft']) dx = -speed;
    if (this.keys['KeyD'] || this.keys['ArrowRight']) dx = speed;

    // Normalize diagonal
    if (dx !== 0 && dy !== 0) { dx *= 0.707; dy *= 0.707; }

    // Direction
    if (dy < -0.5) p.dir = 'up';
    else if (dy > 0.5) p.dir = 'down';
    else if (dx < -0.5) p.dir = 'left';
    else if (dx > 0.5) p.dir = 'right';

    // Move with collision
    var map = this.getMap();
    var newX = p.x + dx * 0.06;
    var newY = p.y + dy * 0.06;

    if (this.canMoveTo(newX, p.y, map)) p.x = newX;
    if (this.canMoveTo(p.x, newY, map)) p.y = newY;

    // Clamp to map
    p.x = Math.max(0.5, Math.min(map[0].length - 0.5, p.x));
    p.y = Math.max(0.5, Math.min(map.length - 0.5, p.y));

    // Interact (E key)
    if (this.keys['KeyE'] && p.task === null) {
      this.tryInteract(p, map);
    }

    // Update task
    if (p.task) {
      p.taskProgress += 0.008;
      if (p.taskProgress >= 1) {
        this.completeTask(p);
      }
    }

    // Broadcast position
    if (now - this.lastBroadcast > this.BROADCAST_INTERVAL) {
      this.broadcastPosition();
      this.lastBroadcast = now;
    }

    // Clean stale remote players
    var self = this;
    var cutoff = now - 15000;
    Object.keys(this.remotePlayers).forEach(function(id) {
      if (self.remotePlayers[id].lastSeen < cutoff) {
        delete self.remotePlayers[id];
      }
    });
  },

  canMoveTo: function(x, y, map) {
    var tx = Math.floor(x);
    var ty = Math.floor(y);
    if (ty < 0 || ty >= map.length || tx < 0 || tx >= map[0].length) return false;
    return this.TILE_TYPES[map[ty][tx]].walkable;
  },

  tryInteract: function(p, map) {
    var tx = Math.floor(p.x);
    var ty = Math.floor(p.y);
    if (!map[ty] || !map[ty][tx]) return;
    var tile = map[ty][tx];
    var info = this.TILE_TYPES[tile];
    if (!info.interact) {
      // Check adjacent tiles
      var dirs = [[0,-1],[0,1],[-1,0],[1,0]];
      for (var i = 0; i < dirs.length; i++) {
        var nx = tx + dirs[i][0], ny = ty + dirs[i][1];
        if (map[ny] && map[ny][nx] && this.TILE_TYPES[map[ny][nx]].interact) {
          tile = map[ny][nx]; break;
        }
      }
    }

    if (tile === 2 || tile === 15) {
      // Assembly / Workstation
      p.task = 'Assembling module components...';
      p.taskProgress = 0;
      p.taskType = 'assembly';
    } else if (tile === 11) {
      p.task = 'Loading delivery truck...';
      p.taskProgress = 0;
      p.taskType = 'loading';
    } else if (tile === 8) {
      p.task = 'Inspecting building frame...';
      p.taskProgress = 0;
      p.taskType = 'inspection';
    } else if (tile === 5) {
      p.task = 'Reviewing project documents...';
      p.taskProgress = 0;
      p.taskType = 'review';
    }

    if (p.task) {
      document.getElementById('current-task').textContent = p.task;
    }
  },

  completeTask: function(p) {
    var rewards = { assembly: {xp:15, money:35}, loading: {xp:12, money:25}, inspection: {xp:20, money:40}, review: {xp:10, money:20} };
    var r = rewards[p.taskType] || {xp:10, money:20};
    p.xp += r.xp;
    p.balance += r.money;
    p.reputation += 1;

    // Level up check
    var needed = getXPForLevel(p.level);
    if (p.xp >= needed) {
      p.level++;
      p.xp -= needed;
      this.addChat('system', '🎉 LEVEL UP! You are now Level ' + p.level + '!');
      if (p.career && p.level >= 5) {
        this.addChat('system', '🔓 You may now be eligible for a promotion!');
      }
    }

    document.getElementById('task-progress').style.width = '0%';
    document.getElementById('current-task').textContent = 'Task complete! +$' + r.money + ' +' + r.xp + 'XP';
    this.updateTopBar();
    this.updateProfileStats();
    this.addChat('system', '✅ Task completed: +$' + r.money + ', +' + r.xp + ' XP');

    p.task = null;
    p.taskProgress = 0;
    p.taskType = null;

    setTimeout(function() {
      document.getElementById('current-task').textContent = 'Walk to a workstation to begin';
    }, 3000);

    // Check contract progress
    this.checkContractProgress();
  },

  // ═══════════ RENDER ═══════════
  render: function() {
    var ctx = this.ctx;
    var cw = this.canvas.width;
    var ch = this.canvas.height;
    ctx.clearRect(0, 0, cw, ch);

    var map = this.getMap();
    if (!map) return;
    var p = this.player;
    var T = this.TILE;

    // Center camera on player
    var camX = p.x * T - cw / 2;
    var camY = p.y * T - ch / 2;
    this.camera.x = camX;
    this.camera.y = camY;

    ctx.save();
    ctx.translate(-camX, -camY);

    // Draw tiles
    for (var y = 0; y < map.length; y++) {
      for (var x = 0; x < map[y].length; x++) {
        var tile = map[y][x];
        var info = this.TILE_TYPES[tile];
        var sx = x * T, sy = y * T;

        // Culling
        if (sx + T < camX || sx > camX + cw || sy + T < camY || sy > camY + ch) continue;

        ctx.fillStyle = info.color;
        ctx.fillRect(sx, sy, T, T);

        // Subtle grid lines
        ctx.strokeStyle = 'rgba(255,255,255,0.03)';
        ctx.strokeRect(sx, sy, T, T);

        // Tile-specific details
        if (tile === 1) {
          // Wall - darker edge
          ctx.fillStyle = 'rgba(0,0,0,0.2)';
          ctx.fillRect(sx + T-2, sy, 2, T);
          ctx.fillRect(sx, sy + T-2, T, 2);
        } else if (tile === 2 || tile === 15) {
          // Workstation icon
          ctx.fillStyle = 'rgba(245,158,11,0.3)';
          ctx.fillRect(sx + T*0.15, sy + T*0.15, T*0.7, T*0.7);
          ctx.fillStyle = '#f59e0b';
          ctx.font = (T*0.5) + 'px sans-serif';
          ctx.textAlign = 'center';
          ctx.fillText('⚙', sx + T/2, sy + T*0.65);
        } else if (tile === 3) {
          // Conveyor arrows
          ctx.strokeStyle = 'rgba(245,158,11,0.15)';
          ctx.lineWidth = 1;
          for (var i = 0; i < 3; i++) {
            var ax = sx + 8 + i * (T-16)/2;
            ctx.beginPath();
            ctx.moveTo(ax, sy + T*0.3);
            ctx.lineTo(ax, sy + T*0.7);
            ctx.stroke();
          }
        } else if (tile === 4) {
          ctx.fillStyle = 'rgba(0,0,0,0.2)';
          ctx.fillRect(sx+2, sy+2, T-4, T-4);
        } else if (tile === 8) {
          ctx.strokeStyle = 'rgba(210,140,60,0.4)';
          ctx.lineWidth = 2;
          ctx.strokeRect(sx+3, sy+3, T-6, T-6);
        } else if (tile === 9) {
          ctx.fillStyle = 'rgba(239,68,68,0.3)';
          ctx.fillRect(sx + T*0.2, sy + T*0.2, T*0.6, T*0.6);
        }
      }
    }

    // Draw remote players
    var self = this;
    Object.keys(this.remotePlayers).forEach(function(id) {
      var rp = self.remotePlayers[id];
      // Interpolate
      if (rp.targetX !== undefined) {
        rp.px = rp.px || rp.targetX;
        rp.py = rp.py || rp.targetY;
        rp.px += (rp.targetX - rp.px) * 0.3;
        rp.py += (rp.targetY - rp.py) * 0.3;
      }
      var rx = rp.px !== undefined ? rp.px : rp.x * T + T/2;
      var ry = rp.py !== undefined ? rp.py : rp.y * T + T/2;

      self.drawPlayer(ctx, rx, ry, rp.color, rp.name, 0.6);
    });

    // Draw local player
    this.drawPlayer(ctx, p.x * T, p.y * T, p.color, p.name, 1);

    ctx.restore();

    // Draw task progress in sidebar
    if (p.task) {
      document.getElementById('task-progress').style.width = (p.taskProgress * 100) + '%';
      document.getElementById('current-task').textContent = p.task + ' (' + Math.floor(p.taskProgress * 100) + '%)';
    }

    // Draw nearby players in sidebar
    this.renderNearbyPlayers();

    // Draw minimap
    this.renderMinimap(map);
  },

  drawPlayer: function(ctx, x, y, color, name, alpha) {
    var T = this.TILE;
    ctx.globalAlpha = alpha;

    // Body circle
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x + T/2, y + T/2, T*0.35, 0, Math.PI*2);
    ctx.fill();

    // Outline
    ctx.strokeStyle = 'rgba(255,255,255,0.3)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Name tag
    ctx.fillStyle = 'rgba(0,0,0,0.8)';
    var tw = ctx.measureText(name).width;
    ctx.fillRect(x + T/2 - tw/2 - 6, y - 4, tw + 12, 16);
    ctx.fillStyle = '#fff';
    ctx.font = '10px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(name, x + T/2, y + 8);

    // Direction indicator
    ctx.fillStyle = '#fff';
    ctx.font = '14px sans-serif';
    ctx.fillText('▼', x + T/2, y + T + 14);

    ctx.globalAlpha = 1;
  },

  renderNearbyPlayers: function() {
    var el = document.getElementById('nearby-players');
    var nearby = [];
    var px = this.player.x, py = this.player.y;
    var self = this;
    Object.keys(this.remotePlayers).forEach(function(id) {
      var rp = self.remotePlayers[id];
      var dx = rp.x - px, dy = rp.y - py;
      var dist = Math.sqrt(dx*dx + dy*dy);
      if (dist < 10) nearby.push(rp);
    });
    if (nearby.length === 0) {
      el.innerHTML = '<span class="dim">No one nearby</span>';
    } else {
      el.innerHTML = nearby.map(function(p) {
        return '<div style="font-size:11px;margin:2px 0;">' +
          '<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:'+p.color+';margin-right:6px;"></span>' +
          p.name + ' <span class="dim" style="font-size:10px">' + (p.career || 'Worker') + '</span></div>';
      }).join('');
    }
  },

  renderMinimap: function(map) {
    var mctx = this.minimapCtx;
    var mw = 160, mh = 160;
    mctx.clearRect(0, 0, mw, mh);
    mctx.fillStyle = 'rgba(0,0,0,0.9)';
    mctx.fillRect(0, 0, mw, mh);

    var scaleX = mw / map[0].length;
    var scaleY = mh / map.length;
    var scale = Math.min(scaleX, scaleY);

    for (var y = 0; y < map.length; y++) {
      for (var x = 0; x < map[y].length; x++) {
        var t = map[y][x];
        mctx.fillStyle = this.TILE_TYPES[t] ? this.TILE_TYPES[t].color : '#000';
        mctx.fillRect(x*scale, y*scale, scale, scale);
      }
    }

    // Player dot
    mctx.fillStyle = '#f59e0b';
    mctx.beginPath();
    mctx.arc(this.player.x*scale, this.player.y*scale, 3, 0, Math.PI*2);
    mctx.fill();
    mctx.strokeStyle = '#fff';
    mctx.lineWidth = 1;
    mctx.stroke();

    // Remote players
    var self = this;
    Object.keys(this.remotePlayers).forEach(function(id) {
      var rp = self.remotePlayers[id];
      mctx.fillStyle = rp.color || '#3b82f6';
      mctx.fillRect(rp.x*scale-1.5, rp.y*scale-1.5, 3, 3);
    });
  },

  // ═══════════ KEY HANDLING ═══════════
  onKeyDown: function(e) {
    // Don't block typing in chat input
    if (document.activeElement && document.activeElement.id === 'chat-input') return;
    var GAME_KEYS = ['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight',
      'KeyE','KeyF','Tab','Escape'];
    if (GAME_KEYS.indexOf(e.code) !== -1) {
      e.preventDefault();
      Game.keys[e.code] = true;
    }
  },

  onKeyUp: function(e) {
    Game.keys[e.code] = false;
  },

  handleChat: function(e) {
    if (e.key !== 'Enter') return;
    var input = document.getElementById('chat-input');
    var msg = input.value.trim();
    if (!msg) return;
    input.value = '';

    var p = this.player;
    this.addChat(p.name, msg);

    if (this.channel) {
      this.channel.send({
        type: 'broadcast',
        event: 'chat',
        payload: { id: p.id, name: p.name, text: msg }
      });
    }
  },

  addChat: function(name, msg) {
    var box = document.getElementById('chat-box');
    var cls = name === 'system' ? 'chat-system' : '';
    box.innerHTML += '<div class="chat-msg ' + cls + '"><span class="chat-name">' +
      (name === 'system' ? '' : name + ': ') + '</span>' + msg + '</div>';
    box.scrollTop = box.scrollHeight;

    // Keep only last 100 messages
    var lines = box.innerHTML.split('</div>');
    if (lines.length > 100) {
      lines = lines.slice(lines.length - 100);
      box.innerHTML = lines.join('</div>');
    }
  },

  // ═══════════ LOCATIONS ═══════════
  teleport: function(loc) {
    var map = this.maps[loc];
    if (!map) return;

    this.currentLocation = loc;

    // Find a spawn point
    for (var y = 0; y < map.length; y++) {
      for (var x = 0; x < map[0].length; x++) {
        if (this.TILE_TYPES[map[y][x]].walkable) {
          this.player.x = x + 0.5;
          this.player.y = y + 0.5;
          y = map.length; break;
        }
      }
    }

    // Update location label
    var labels = { factory: '🏭 MAIN FACTORY FLOOR', warehouse: '📦 WAREHOUSE', office: '🏢 CORPORATE OFFICE', construction: '🚧 CONSTRUCTION SITE' };
    document.getElementById('location-label').textContent = labels[loc] || 'INSTABUILT';

    // Update location buttons
    document.querySelectorAll('.loc-btn').forEach(function(b) { b.classList.remove('active'); });
    var btn = document.querySelector('.loc-btn[onclick*="' + loc + '"]');
    if (btn) btn.classList.add('active');

    this.addChat('system', '📍 Teleported to ' + labels[loc]);
  },

  // ═══════════ CAREER MODAL ═══════════
  showCareerModal: function() {
    var grid = document.getElementById('careers-grid');
    var html = '';
    var pLevel = this.player.level;

    CAREERS.forEach(function(c) {
      var locked = pLevel < c.requirements.level;
      html += '<div class="career-card' + (locked ? ' locked' : '') + '"' +
        (locked ? '' : ' onclick="Game.selectCareer(\'' + c.id + '\')"') + '>' +
        '<div class="career-icon">' + c.icon + '</div>' +
        '<div class="career-name">' + c.name + '</div>' +
        '<div class="career-salary">$' + c.salary.toLocaleString() + '/mo</div>' +
        '<div class="career-req">' + (locked ? 'Requires Lvl ' + c.requirements.level : c.category) + '</div>' +
        '</div>';
    });

    grid.innerHTML = html;
    document.getElementById('career-modal').classList.add('active');
  },

  selectCareer: function(id) {
    var c = getCareer(id);
    if (!c) return;
    if (this.player.level < c.requirements.level) {
      this.addChat('system', '❌ You need Level ' + c.requirements.level + ' for ' + c.name);
      return;
    }

    this.player.career = c;
    document.getElementById('career-modal').classList.remove('active');
    this.player.color = c.color;
    this.addChat('system', '🎯 Career selected: ' + c.name + ' ($' + c.salary.toLocaleString() + '/mo)');
    this.updateTopBar();
    this.updateProfileStats();

    // Teleport to career location
    this.teleport(c.workLocation);
  },

  skipCareer: function() {
    document.getElementById('career-modal').classList.remove('active');
    this.addChat('system', '⚠ No career selected. You can choose one later from your Profile.');
  },

  // ═══════════ CONTRACTS ═══════════
  activeContracts: [],
  CONTRACT_TEMPLATES: [
    { tier:'bronze', name:'Small Office Module', desc:'Assemble and deliver 5 office wall panels', xp:30, reward:150, location:'factory' },
    { tier:'bronze', name:'Basic Wiring Job', desc:'Wire 3 modular units to code', xp:40, reward:200, location:'construction' },
    { tier:'silver', name:'Warehouse Restock', desc:'Move 10 pallets to storage and update inventory', xp:60, reward:350, location:'warehouse' },
    { tier:'silver', name:'Multi-Unit Frame', desc:'Weld steel frames for 4 apartment modules', xp:75, reward:500, location:'construction' },
    { tier:'silver', name:'Showroom Delivery', desc:'Transport 3 display modules to client site', xp:55, reward:400, location:'warehouse' },
    { tier:'gold', name:'Commercial Complex', desc:'Complete full MEP installation for commercial building', xp:150, reward:1200, location:'construction' },
    { tier:'gold', name:'Hospital Wing', desc:'Manufacture and deliver 20 specialized medical modules', xp:200, reward:2500, location:'factory' },
    { tier:'gold', name:'Corporate HQ Design', desc:'Design complete modular headquarters layout', xp:180, reward:3000, location:'office' }
  ],

  renderContracts: function() {
    var grid = document.getElementById('contracts-grid');
    var html = '';
    var self = this;

    // Active contracts
    this.activeContracts.forEach(function(c, i) {
      html += '<div class="contract-card" onclick="Game.viewContract(' + i + ')">' +
        '<div class="contract-tier ' + c.tier + '">' + c.tier.toUpperCase() + ' · IN PROGRESS</div>' +
        '<h3>' + c.name + '</h3>' +
        '<p style="font-size:12px;color:var(--text-secondary);margin:6px 0;">' + c.desc + '</p>' +
        '<div class="contract-meta">' +
        '<span class="contract-reward">$' + c.reward.toLocaleString() + '</span>' +
        '<span style="font-size:11px;color:var(--text-dim);">Progress: ' + Math.floor(c.progress*100) + '%</span>' +
        '</div></div>';
    });

    // Available contracts
    var available = this.CONTRACT_TEMPLATES.filter(function(c) {
      return !self.activeContracts.find(function(a) { return a.name === c.name; });
    });

    available.forEach(function(c) {
      html += '<div class="contract-card" onclick="Game.acceptContract(\'' + c.name + '\')">' +
        '<div class="contract-tier ' + c.tier + '">' + c.tier.toUpperCase() + ' · AVAILABLE</div>' +
        '<h3>' + c.name + '</h3>' +
        '<p style="font-size:12px;color:var(--text-secondary);margin:6px 0;">' + c.desc + '</p>' +
        '<div class="contract-meta">' +
        '<span class="contract-reward">$' + c.reward.toLocaleString() + '</span>' +
        '<span class="contract-deadline">+'+c.xp+' XP</span>' +
        '</div></div>';
    });

    grid.innerHTML = html;
  },

  acceptContract: function(name) {
    var c = this.CONTRACT_TEMPLATES.find(function(x) { return x.name === name; });
    if (!c) return;
    if (this.activeContracts.length >= 3) {
      this.addChat('system', '❌ Maximum 3 active contracts. Complete one first.');
      return;
    }
    c.progress = 0;
    this.activeContracts.push(c);
    this.addChat('system', '📋 Contract accepted: ' + c.name + ' ($' + c.reward.toLocaleString() + ')');
    this.renderContracts();
  },

  checkContractProgress: function() {
    if (this.activeContracts.length === 0) return;
    var p = this.player;
    var self = this;
    var updated = false;

    this.activeContracts.forEach(function(c) {
      if (p.task && p.taskType && c.location === self.currentLocation) {
        c.progress += 0.12 + Math.random() * 0.08;
        if (c.progress >= 1) {
          c.progress = 1;
          p.balance += c.reward;
          p.xp += c.xp;
          p.reputation += 5;
          p.contractsDone++;
          self.addChat('system', '🏆 Contract COMPLETE: ' + c.name + ' ($' + c.reward.toLocaleString() + ', +' + c.xp + ' XP)');
          updated = true;
        }
      }
    });

    if (updated) {
      this.activeContracts = this.activeContracts.filter(function(c) { return c.progress < 1; });
      this.updateTopBar();
      this.updateProfileStats();
    }
  },

  viewContract: function(i) {
    var c = this.activeContracts[i];
    if (!c) return;
    document.getElementById('contract-modal').classList.add('active');
    document.getElementById('contract-modal-title').textContent = c.name;
    document.getElementById('contract-modal-body').innerHTML =
      '<p>' + c.desc + '</p>' +
      '<p style="margin-top:12px;"><strong>Tier:</strong> ' + c.tier.toUpperCase() + '</p>' +
      '<p><strong>Reward:</strong> $' + c.reward.toLocaleString() + ' + ' + c.xp + ' XP</p>' +
      '<p><strong>Location:</strong> ' + c.location + '</p>' +
      '<p><strong>Progress:</strong> ' + Math.floor(c.progress*100) + '%</p>';
    document.getElementById('contract-accept-btn').style.display = 'none';
  },

  // ═══════════ PROFILE ═══════════
  renderProfile: function() {
    var p = this.player;
    document.getElementById('profile-name').textContent = p.name;
    document.getElementById('profile-role').textContent = p.career ? p.career.name : 'Unassigned';
    document.getElementById('profile-avatar').textContent = p.career ? p.career.icon : '👷';
    this.updateProfileStats();

    // XP bar
    var needed = getXPForLevel(p.level);
    document.getElementById('xp-bar').style.width = (p.xp / needed * 100) + '%';
    document.getElementById('promotion-hint').textContent =
      p.xp + ' / ' + needed + ' XP to Level ' + (p.level + 1);

    // Equipment
    var eqSlots = document.getElementById('equipment-slots');
    if (p.career) {
      eqSlots.innerHTML = p.career.equipment.map(function(e) {
        return '<div class="eq-slot"><span>' + (e.indexOf('Hat')!==-1 ? '⛑️' : e.indexOf('Goggle')!==-1 ? '🥽' : e.indexOf('Boot')!==-1 ? '🥾' : e.indexOf('Glove')!==-1 ? '🧤' : e.indexOf('Vest')!==-1 ? '🦺' : e.indexOf('Belt')!==-1 ? '🔧' : e.indexOf('Phone')!==-1 ? '📱' : e.indexOf('Tablet')!==-1 ? '📋' : e.indexOf('Laptop')!==-1 ? '💻' : e.indexOf('Badge')!==-1 ? '🪪' : e.indexOf('Radio')!==-1 ? '📻' : e.indexOf('Harness')!==-1 ? '🪢' : '📦') + '</span>' + e + '</div>';
      }).join('');
      if (p.career.vehicle) {
        eqSlots.innerHTML += '<div class="eq-slot"><span>🚗</span>' + p.career.vehicle + '</div>';
      }
    } else {
      eqSlots.innerHTML = '<div class="eq-slot empty"><span>🪪</span>ID Badge</div><div class="eq-slot empty"><span>⛑️</span>No Equipment</div>';
    }

    // Promotion path
    if (p.career) {
      var promoHtml = '<div style="margin-top:16px;"><h3>Promotion Path</h3>';
      p.career.promotionPath.forEach(function(title, i) {
        var achieved = i === 0 || (i === 1 && p.level >= 3) || (i === 2 && p.level >= 6);
        promoHtml += '<div style="padding:6px 0;font-size:13px;color:' +
          (i === 0 ? 'var(--accent)' : achieved ? 'var(--text-primary)' : 'var(--text-dim)') + '">' +
          (i === 0 ? '⭐ ' : i === 1 ? '➤ ' : '➤ ') + title +
          (i === 0 ? ' (Current)' : achieved ? ' (Unlocked)' : ' (Locked)') + '</div>';
      });
      promoHtml += '</div>';
      document.getElementById('promotion-hint').insertAdjacentHTML('afterend', promoHtml);
    }
  },

  updateProfileStats: function() {
    var p = this.player;
    var statLevel = document.getElementById('stat-level');
    var statXP = document.getElementById('stat-xp');
    var statSalary = document.getElementById('stat-salary');
    var statBalance = document.getElementById('stat-balance');
    var statContracts = document.getElementById('stat-contracts');
    var statRep = document.getElementById('stat-reputation');
    if (statLevel) statLevel.textContent = p.level;
    if (statXP) statXP.textContent = p.xp + ' / ' + getXPForLevel(p.level);
    if (statSalary) statSalary.textContent = p.career ? '$' + p.career.salary.toLocaleString() + '/mo' : '$0/mo';
    if (statBalance) statBalance.textContent = '$' + p.balance.toLocaleString();
    if (statContracts) statContracts.textContent = p.contractsDone;
    if (statRep) statRep.textContent = p.reputation;
  },

  // ═══════════ LEADERBOARD ═══════════
  renderLeaderboard: function() {
    var tbody = document.getElementById('leaderboard-body');
    // Local + remote players for now
    var players = [this.player];
    var self = this;
    Object.keys(this.remotePlayers).forEach(function(id) {
      players.push(self.remotePlayers[id]);
    });

    // Sort by reputation
    players.sort(function(a, b) { return (b.reputation || 0) - (a.reputation || 0); });

    tbody.innerHTML = players.map(function(p, i) {
      var rankClass = i === 0 ? 'rank-1' : i === 1 ? 'rank-2' : i === 2 ? 'rank-3' : '';
      return '<tr>' +
        '<td class="' + rankClass + '">' + (i+1) + '</td>' +
        '<td>' + (p.name || 'Unknown') + '</td>' +
        '<td>' + (p.career ? p.career.name : 'Unassigned') + '</td>' +
        '<td>' + (p.level || 1) + '</td>' +
        '<td>' + (p.reputation || 0) + '</td>' +
        '<td>' + (p.contractsDone || 0) + '</td>' +
        '</tr>';
    }).join('');
  },

  // ═══════════ TOP BAR ═══════════
  updateTopBar: function() {
    var p = this.player;
    document.querySelector('.brief-role').textContent = p.career ? p.career.name : 'Applicant';
    document.querySelector('.brief-money').textContent = '$' + p.balance.toLocaleString();
  },

  // ═══════════ SUPABASE REALTIME ═══════════
  setupRealtime: function() {
    if (!supabase) {
      this.addChat('system', '⚠ Multiplayer disabled (auth not configured)');
      return;
    }

    var self = this;
    this.channel = supabase.channel('instabuilt-world', {
      config: { presence: { key: this.player.id } }
    });

    this.channel
      .on('broadcast', { event: 'player-move' }, function(payload) {
        var p = payload.payload;
        if (p.id === self.player.id) return;
        if (!self.remotePlayers[p.id]) {
          self.remotePlayers[p.id] = {};
        }
        var rp = self.remotePlayers[p.id];
        rp.name = p.name;
        rp.color = p.color;
        rp.career = p.career;
        rp.level = p.level;
        rp.reputation = p.reputation;
        rp.targetX = p.x * self.TILE + self.TILE / 2;
        rp.targetY = p.y * self.TILE + self.TILE / 2;
        rp.x = p.x; rp.y = p.y;
        rp.lastSeen = Date.now();
        rp.px = rp.px || rp.targetX;
        rp.py = rp.py || rp.targetY;
      })
      .on('broadcast', { event: 'chat' }, function(payload) {
        var p = payload.payload;
        if (p.id === self.player.id) return;
        self.addChat(p.name, p.text);
      })
      .subscribe(function(status) {
        if (status === 'SUBSCRIBED') {
          self.addChat('system', '🟢 Connected to InstaBuilt network');
        }
      });
  },

  broadcastPosition: function() {
    if (!this.channel) return;
    var p = this.player;
    this.channel.send({
      type: 'broadcast',
      event: 'player-move',
      payload: {
        id: p.id,
        name: p.name,
        x: p.x, y: p.y,
        color: p.color,
        career: p.career ? p.career.name : null,
        level: p.level,
        reputation: p.reputation,
        contractsDone: p.contractsDone
      }
    });
  },

  // ═══════════ LIFECYCLE ═══════════
  pause: function() { this.paused = true; },
  resume: function() { this.paused = false; },

  cleanup: function() {
    this.running = false;
    if (this.animFrame) cancelAnimationFrame(this.animFrame);
    if (this.channel) {
      supabase.removeChannel(this.channel);
      this.channel = null;
    }
    this.remotePlayers = {};
    this.activeContracts = [];
  }
};

// ═══════════ BOOTSTRAP ═══════════
loadSupabase(initAuth);
